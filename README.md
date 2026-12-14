# Mortgage Advisor VoiceAI

A voice-powered mortgage advisor built on the **Gemini Live API** and **Google ADK**. Talk naturally about mortgage options, rates, and lending products — and interrupt mid-sentence when you have questions.

## Quick Start

```bash
uv sync
cp .env.example .env          # paste your GOOGLE_API_KEY (Gemini Developer API / AI Studio, not Vertex)

uv run uvicorn mortgage.server:app --port 8000     # open http://localhost:8000
```

Open <http://localhost:8000>, tap the microphone and start talking about your mortgage needs.

## Project Structure

| Folder | Description |
|--------|-------------|
| `mortgage/` | Main application — voice agent, tools, policies, and frontend |
| `assets/mortgage/` | Mortgage product data and knowledge base |
| `tests/` | Test suite (246 automated tests) plus 12 golden eval scenarios |
| `docs/` | All documentation (requirements, user stories, ADRs, architecture) |
| `deployment/` | Docker and deployment configurations |
| `.github/workflows/` | CI/CD pipelines |

## Documentation

| Document | Description |
|----------|-------------|
| [docs/HomeFirst_AI_Documentation_WithEvals.docx](docs/HomeFirst_AI_Documentation_WithEvals.docx) | Requirements, use cases, business rules, NFRs, cost analysis and eval framework |
| [docs/ARCHITECTURE_CLARIFICATION.md](docs/ARCHITECTURE_CLARIFICATION.md) | Current multi-agent architecture (Sam, Mac, Ivy as ADK sub_agents) |
| [docs/COMPLIANCE_TRACEABILITY.md](docs/COMPLIANCE_TRACEABILITY.md) | Business rule → regulation → test traceability matrix |
| [docs/EVALUATION_RESPONSE.md](docs/EVALUATION_RESPONSE.md) | How each capstone evaluation gap was addressed, and what is still open |
| [docs/adr/](docs/adr/) | Architecture Decision Records 0001–0006 (HTML and DOCX) |
| [docs/architecture-with-langfuse.mmd](docs/architecture-with-langfuse.mmd) | Architecture diagram (Mermaid) |
| [docs/HomeFirst_AI_Final_Presentation.pptx](docs/HomeFirst_AI_Final_Presentation.pptx) | Final capstone presentation ([PDF](docs/HomeFirst_AI_Final_Presentation.pdf)) |
| [deployment/README.html](deployment/README.html) | Docker and Cloud Run deployment |

Superseded drafts and one-off document scripts are kept in [docs/archive/](docs/archive/) for history.

## Commands

| Command | Description |
|---------|-------------|
| `uv run uvicorn mortgage.server:app --port 8000` | Start the mortgage advisor |
| `uv run pytest` | Run tests with coverage |
| `uv run ruff check mortgage/ tests/` | Lint code |
| `uv run ruff format mortgage/ tests/` | Format code |
| `uv run ruff check --select S mortgage/` | Security lint (Bandit rules) |
| `uv run mypy mortgage/` | Type check |
| `pre-commit run --all-files` | Run all pre-commit checks |

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /health` | Comprehensive health check |
| `GET /healthz` | Liveness probe |
| `GET /readyz` | Readiness probe |
| `GET /info` | Application info |
| `GET /metrics` | Metrics for monitoring |
| `WS /ws` | Voice WebSocket |

## Key Features

- **Multi-Agent System**: Three specialized agents using ADK sub_agents pattern
  - **Sam** (Supervisor): Greets callers, routes to specialists
  - **Mac** (Origination): HELOC eligibility, rates, new loans
  - **Ivy** (Servicing): Balance, payments, autopay, account changes
- **Policy Door**: Every tool call validated for compliance via `before_tool_callback`
- **State Rules**: Texas, California, Florida HELOC regulations enforced in code
- **Two-Level Verification**: Basic (name + phone) and strong (DOB + balance) identity checks
- **Payment Authorization**: Three-step flow (prepare → readback → confirm) with explicit consent
- **Fail-Closed Design**: Unknown states route to human loan officer

## Notes

- **Voice** uses Gemini Live native voices (`LIVE_VOICE`, default `Aoede`)
- **Barge-in** is client-side for instant response when you interrupt
- Requires a Gemini API key from AI Studio (not Vertex)


## Running Locally

1. **Start the server** (from the repository root):

   ```bash
   uv run uvicorn mortgage.server:app --port 8000
   ```

   - Web UI: <http://localhost:8000> (tap the microphone to talk)
   - Health: <http://localhost:8000/health>
   - WebSocket: `ws://localhost:8000/ws`

2. **Run the test caller** (in a second terminal, from the repository root):

   ```bash
   uv run python scripts/test_caller_agent.py                            # all 6 scenarios
   uv run python scripts/test_caller_agent.py --scenario heloc_eligible  # one scenario
   uv run python scripts/test_caller_agent.py --dry-run                  # list scenarios only
   ```

3. **Verify traces in Langfuse** (optional, needs the Langfuse keys in `.env`):

   ```bash
   uv run python scripts/verify_langfuse.py
   ```

See [.env.example](.env.example) for every supported environment variable. Only `GOOGLE_API_KEY` is required.

## AI Evaluation Framework

12 golden scenarios in `tests/evals/golden_conversations.json`, each mapped to the business rules it checks,
are graded on four metrics: tool accuracy, response completeness, disclaimer compliance and regulatory compliance.

> **Current status:** the runner grades the mock responses defined in `tests/evals/eval_runner.py`.
> That proves the grading logic and the scenario definitions; it does **not** yet measure live model quality,
> so its pass rate should not be quoted as an AI accuracy figure. Next step: grade real call transcripts
> (for example from the test caller or Langfuse traces).

```bash
uv run python -m tests.evals.eval_runner                                       # all scenarios
uv run python -m tests.evals.eval_runner --scenario HELOC_TX_PRIMARY_ELIGIBLE  # one scenario
uv run python -m tests.evals.eval_runner --category origination                # one category
```

The runner prints a report card and writes `tests/evals/eval_report.json` (not committed).
