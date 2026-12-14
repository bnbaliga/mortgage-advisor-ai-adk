"""Tests for per-call cost tracking and cost targets (mortgage/cost_tracking.py)."""

import logging
from datetime import timedelta

import pytest
from mortgage.cost_tracking import PRICING, CallCost, CostTargets, CostTracker, get_tracker

from mortgage import cost_tracking

TYPICAL_CALL = {"audio_input": 15_000, "audio_output": 10_000}  # ~3-minute voice call


def expected_cost(audio_in=0, audio_out=0, text_in=0, text_out=0) -> float:
    return round(
        audio_in / 1e6 * PRICING["audio_input_per_1m"]
        + audio_out / 1e6 * PRICING["audio_output_per_1m"]
        + text_in / 1e6 * PRICING["text_input_per_1m"]
        + text_out / 1e6 * PRICING["text_output_per_1m"],
        6,
    )


# ------------------------------------------------------------------ targets ---


def test_default_targets():
    t = CostTargets()
    assert t.target_cost_per_call == 0.08
    assert t.max_cost_per_call == 0.25
    assert t.alert_threshold == 0.50
    assert t.target_cost_per_call < t.max_cost_per_call < t.alert_threshold


def test_targets_from_env(monkeypatch):
    monkeypatch.setenv("COST_MAX_PER_CALL", "0.30")
    monkeypatch.setenv("COST_TARGET_PER_CALL", "0.10")
    monkeypatch.setenv("COST_ALERT_THRESHOLD", "0.75")
    monkeypatch.setenv("COST_MAX_AUDIO_INPUT", "1000")
    monkeypatch.setenv("COST_MAX_AUDIO_OUTPUT", "2000")
    monkeypatch.setenv("COST_MAX_DURATION", "120")
    t = CostTargets.from_env()
    assert (t.max_cost_per_call, t.target_cost_per_call, t.alert_threshold) == (0.30, 0.10, 0.75)
    assert (t.max_audio_input_tokens, t.max_audio_output_tokens) == (1000, 2000)
    assert t.max_call_duration_seconds == 120


# ---------------------------------------------------------------- call cost ---


def test_new_call_costs_nothing():
    c = CallCost(session_id="s1")
    assert c.cost_usd == 0
    assert c.total_tokens == 0


def test_cost_uses_token_pricing_by_modality():
    c = CallCost(session_id="s1")
    c.add_usage(
        {"audio_input": 15_000, "audio_output": 10_000, "text_input": 2_000, "text_output": 500}
    )
    assert c.cost_usd == expected_cost(15_000, 10_000, 2_000, 500)
    assert c.total_tokens == 27_500


def test_typical_call_is_under_target():
    """A ~3-minute call should cost well under the $0.08 target (about $0.03)."""
    c = CallCost(session_id="s1")
    c.add_usage(TYPICAL_CALL)
    assert c.cost_usd < CostTargets().target_cost_per_call


def test_usage_accumulates_and_cache_is_invalidated():
    c = CallCost(session_id="s1")
    c.add_usage({"audio_output": 100_000})
    first = c.cost_usd
    c.add_usage({"audio_output": 100_000})
    assert c.cost_usd == pytest.approx(first * 2)
    assert c.audio_output_tokens == 200_000


def test_unknown_usage_keys_are_ignored():
    c = CallCost(session_id="s1")
    c.add_usage({"video_input": 999})
    assert c.total_tokens == 0


def test_duration_and_to_dict():
    c = CallCost(session_id="s1")
    assert c.to_dict()["end_time"] is None
    assert c.duration_seconds >= 0  # still running
    c.finalize()
    c.end_time = c.start_time + timedelta(seconds=90)
    d = c.to_dict()
    assert d["session_id"] == "s1"
    assert d["duration_seconds"] == 90
    assert d["tokens"]["total"] == 0
    assert d["end_time"] is not None


# ------------------------------------------------------------------ tracker ---


@pytest.fixture
def tracker():
    return CostTracker(targets=CostTargets())


def test_tracker_lifecycle(tracker):
    tracker.start_call("a")
    assert tracker.get_call("a") is not None
    tracker.add_usage("a", TYPICAL_CALL)
    ended = tracker.end_call("a")
    assert ended is not None and ended.end_time is not None
    assert tracker.get_call("a") is None
    assert tracker.get_last_call()["session_id"] == "a"


def test_usage_for_unknown_call_is_ignored(tracker):
    tracker.add_usage("missing", TYPICAL_CALL)
    assert tracker.end_call("missing") is None
    assert tracker.get_last_call() is None


def test_empty_summary_reports_targets(tracker):
    s = tracker.get_summary()
    assert s["total_calls"] == 0
    assert s["targets"]["target_per_call"] == 0.08


def test_summary_counts_calls_over_target_and_max(tracker):
    tracker.start_call("cheap")
    tracker.add_usage("cheap", TYPICAL_CALL)
    tracker.end_call("cheap")

    tracker.start_call("pricey")
    tracker.add_usage("pricey", {"audio_output": 150_000})  # ~$0.32 at default pricing
    tracker.end_call("pricey")

    tracker.start_call("active")

    s = tracker.get_summary()
    assert s["total_calls"] == 2
    assert s["active_calls"] == 1
    assert s["calls_over_target"] == 1
    assert s["calls_over_max"] == 1
    assert s["total_cost_usd"] == round(
        expected_cost(15_000, 10_000) + expected_cost(audio_out=150_000), 4
    )


def test_high_cost_and_token_alerts_are_logged(caplog):
    t = CostTracker(targets=CostTargets(alert_threshold=0.01, max_audio_input_tokens=10))
    t.start_call("x")
    with caplog.at_level(logging.WARNING, logger="mortgage.cost_tracking"):
        t.add_usage("x", TYPICAL_CALL)
    assert "HIGH_COST_ALERT" in caplog.text
    assert "TOKEN_LIMIT_ALERT" in caplog.text


def test_no_alert_for_normal_call(caplog, tracker):
    tracker.start_call("x")
    with caplog.at_level(logging.WARNING, logger="mortgage.cost_tracking"):
        tracker.add_usage("x", TYPICAL_CALL)
    assert "ALERT" not in caplog.text


def test_final_cost_is_logged_with_status(caplog):
    t = CostTracker(targets=CostTargets(max_cost_per_call=0.0001))
    t.start_call("x")
    t.add_usage("x", TYPICAL_CALL)
    with caplog.at_level(logging.INFO, logger="mortgage.cost_tracking"):
        t.end_call("x")
    assert "CALL_COST session=x" in caplog.text
    assert "status=HIGH" in caplog.text


def test_get_tracker_is_a_singleton(monkeypatch):
    monkeypatch.setattr(cost_tracking, "_tracker", None)
    assert get_tracker() is get_tracker()
