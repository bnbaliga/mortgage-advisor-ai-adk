#!/usr/bin/env python3
"""Langfuse Verification Script: Check observability data after test runs.

This script verifies that test calls are properly traced in Langfuse.

Usage:
    # Verify recent traces
    uv run python scripts/verify_langfuse.py

    # Verify traces from last N hours
    uv run python scripts/verify_langfuse.py --hours 2

    # Show detailed trace info
    uv run python scripts/verify_langfuse.py --verbose

Environment:
    LANGFUSE_PUBLIC_KEY: Your Langfuse public key (required)
    LANGFUSE_SECRET_KEY: Your Langfuse secret key (required)
    LANGFUSE_HOST: Langfuse host (default: https://cloud.langfuse.com)
"""

import argparse
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))


def verify_langfuse_connection() -> bool:
    """Verify Langfuse connection and credentials."""
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")
    host = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")

    if not public_key or not secret_key:
        print("ERROR: Langfuse credentials not configured")
        print("  Set LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY environment variables")
        print("  Get keys at https://cloud.langfuse.com")
        return False

    try:
        from langfuse import Langfuse

        client = Langfuse(
            public_key=public_key,
            secret_key=secret_key,
            host=host,
        )

        # Test auth
        client.auth_check()
        print(f"Connected to Langfuse: {host}")
        print(f"  Public key: {public_key[:20]}...")
        return True

    except ImportError:
        print("ERROR: langfuse package not installed")
        print("  Run: uv add langfuse")
        return False
    except Exception as e:
        print(f"ERROR: Failed to connect to Langfuse: {e}")
        return False


def get_recent_traces(hours: int = 1, limit: int = 20) -> list:
    """Get recent traces from Langfuse."""
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")
    host = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")

    try:
        from langfuse import Langfuse

        client = Langfuse(
            public_key=public_key,
            secret_key=secret_key,
            host=host,
        )

        # Note: Langfuse Python SDK doesn't have direct trace listing
        # We'll use the REST API approach
        print(f"\nTo view traces, visit the Langfuse dashboard:")
        print(f"  {host}")
        print(f"\nFilter by:")
        print(f"  - Project: homefirst-ai-mortgage-advisor")
        print(f"  - Tags: mortgage-advisor, voice")
        print(f"  - Time: Last {hours} hour(s)")

        return []

    except Exception as e:
        print(f"Error fetching traces: {e}")
        return []


def print_verification_checklist():
    """Print verification checklist for manual inspection."""
    print("\n" + "=" * 60)
    print("LANGFUSE VERIFICATION CHECKLIST")
    print("=" * 60)

    print("""
After running test_caller_agent.py, verify the following in Langfuse:

1. TRACES CREATED
   [ ] Each test call has a corresponding trace
   [ ] Trace names include session IDs
   [ ] Tags include: mortgage-advisor, voice

2. USAGE TRACKING
   [ ] Input tokens recorded per turn
   [ ] Output tokens recorded per turn
   [ ] Cost estimates calculated
   [ ] Modality breakdown (audio/text) visible

3. TOOL CALLS
   [ ] Tool calls appear as observations
   [ ] Tool inputs are logged (PII redacted)
   [ ] Tool outputs are logged
   [ ] Policy verdicts (allowed/blocked) visible

4. SCORES
   [ ] call_completion score (0.0 or 1.0)
   [ ] conversation_depth score (based on turns)

5. SESSION SUMMARY
   [ ] Final token totals correct
   [ ] Cost estimate reasonable (~$0.02-0.05 per text call)
   [ ] Error status correctly captured

6. COST ANALYSIS
   [ ] Navigate to Model Usage in Langfuse
   [ ] Verify gemini-2.0-flash-live model usage
   [ ] Check cost per trace
   [ ] Verify total cost within budget (~$0.50 for 6 calls)
""")

    print("Dashboard URL: https://cloud.langfuse.com")
    print("=" * 60)


def estimate_expected_metrics(num_calls: int = 6):
    """Print expected metrics for verification."""
    print("\n" + "-" * 40)
    print("EXPECTED METRICS (Approximate)")
    print("-" * 40)

    # Estimates based on text mode testing
    tokens_per_call = 3000  # ~3K tokens per text call
    cost_per_call = 0.003  # ~$0.003 per text call

    total_tokens = tokens_per_call * num_calls
    total_cost = cost_per_call * num_calls

    print(f"""
  Number of calls: {num_calls}

  Per Call (text mode):
    - Tokens: ~{tokens_per_call:,}
    - Cost: ~${cost_per_call:.4f}
    - Turns: 5-8
    - Duration: 30-60 seconds

  Total (all calls):
    - Tokens: ~{total_tokens:,}
    - Cost: ~${total_cost:.4f}
    - Duration: 3-6 minutes

  Note: Voice mode calls would use ~5x more tokens
  due to audio encoding overhead.
""")


def main():
    parser = argparse.ArgumentParser(
        description="Verify Langfuse observability after test runs"
    )
    parser.add_argument(
        "--hours",
        type=int,
        default=1,
        help="Look at traces from last N hours (default: 1)",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Show detailed trace information",
    )
    parser.add_argument(
        "--checklist",
        action="store_true",
        help="Print verification checklist",
    )

    args = parser.parse_args()

    print("=" * 60)
    print("LANGFUSE VERIFICATION")
    print("=" * 60)

    # Check connection
    if not verify_langfuse_connection():
        print("\nLangfuse connection failed. Cannot verify traces.")
        print_verification_checklist()
        sys.exit(1)

    # Get traces
    traces = get_recent_traces(hours=args.hours)

    # Print expected metrics
    estimate_expected_metrics()

    # Print checklist
    print_verification_checklist()


if __name__ == "__main__":
    main()
