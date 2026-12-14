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
| `tests/` | Test suite (230+ automated tests including 12 golden eval scenarios) |
| `docs/` | All documentation (requirements, user stories, ADRs, architecture) |
| `deployment/` | Docker and deployment configurations |
| `.github/workflows/` | CI/CD pipelines |

## Documentation

All documentation is available in HTML and DOCX formats in the `docs/` folder.

| Document | Description |
|----------|-------------|
| [docs/01-business-requirements.html](docs/01-business-requirements.html) | Business Requirements Document |
| [docs/02-user-stories.html](docs/02-user-stories.html) | User Stories and Acceptance Criteria |
| [docs/03-demo-guide.html](docs/03-demo-guide.html) | Demo Walkthrough Guide |
| [docs/04-example-conversations.html](docs/04-example-conversations.html) | Example Conversation Transcripts |
| [docs/05-non-functional-requirements.html](docs/05-non-functional-requirements.html) | Non-Functional Requirements (SLOs, SLAs) |
| [docs/adr/](docs/adr/) | Architecture Decision Records (HTML & DOCX) |
| [docs/wiki/](docs/wiki/) | Technical Architecture Documentation |

## Commands

| Command | Description |
|---------|-------------|
| `uv run uvicorn mortgage.server:app --port 8000` | Start the mortgage advisor |
| `uv run pytest` | Run tests with coverage |
| `uv run ruff check mortgage/` | Lint code |
| `uv run ruff format mortgage/` | Format code |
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


Running Locally

  1. Start the Mortgage Advisor Server

  cd /Users/bnbaliga/Projects/Python/mortgage-advisor-ai-adk

  # Start the server
  uv run uvicorn mortgage.server:app --port 8000

  The server will be available at:
  - Web UI: http://localhost:8000 (tap microphone to talk)
  - Health: http://localhost:8000/health
  - WebSocket: ws://localhost:8000/ws

  2. Run Test Caller (in a separate terminal)

  cd /Users/bnbaliga/Projects/Python/mortgage-advisor-ai-adk

  # Run all 6 test scenarios
  uv run python scripts/test_caller_agent.py

  # Run a specific scenario
  uv run python scripts/test_caller_agent.py --scenario heloc_eligible

  # Dry run (see scenarios without running)
  uv run python scripts/test_caller_agent.py --dry-run

  3. Verify in Langfuse (optional)

  If you have Langfuse configured in .env:
  uv run python scripts/verify_langfuse.py

  Environment Variables (.env)

  Make sure your .env file has:
  GOOGLE_API_KEY=your-gemini-api-key

  # Optional - for Langfuse observability
  LANGFUSE_PUBLIC_KEY=pk-...
  LANGFUSE_SECRET_KEY=sk-...
  LANGFUSE_HOST=https://us.cloud.langfuse.com


## AI Evaluation Framework

The eval framework grades AI response quality using 12 golden test scenarios.
Currently uses mock responses to validate the evaluation logic; next step is to
wire it to grade real model transcripts.

How to Run It

  # Grade all scenarios
  python -m tests.evals.eval_runner

  # Grade just one scenario
  python -m tests.evals.eval_runner --scenario HELOC_TX_PRIMARY_ELIGIBLE

  # Grade a category
  python -m tests.evals.eval_runner --category origination

  The Output (Report Card)

  ======================================================================
  HomeFirst AI - Evaluation Report
  ======================================================================
  SUMMARY
  ----------------------------------------
  Total Scenarios: 12
  Passed: 12
  Failed: 0
  Pass Rate: 100.0%

  METRICS
  ----------------------------------------
  Tool Accuracy:          100.0%
  Response Completeness:  98.1%
  Disclaimer Compliance:  100.0%
  Regulatory Compliance:  100.0%

  SCENARIO RESULTS
  ----------------------------------------
  [PASS] HELOC_TX_PRIMARY_ELIGIBLE
         Tool: 100% | Response: 100%
  [PASS] HELOC_TX_INVESTMENT_DENIED
         Tool: 100% | Response: 77%
  [PASS] BALANCE_INQUIRY_BASIC_VERIFICATION
         Tool: 100% | Response: 100%
  ... (12 scenarios total)