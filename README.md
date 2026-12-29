# mini-mission-ops

Spacecraft operations tooling on a simulated satellite: procedures as code, checked before they run, monitored live, with AI-drafted recovery behind safety gates.

![Mission Ops dashboard](docs/images/dashboard.png)

## Highlights
- **Faster fault detection:** a solar panel fault is now caught after 10 simulated seconds, down from 730.
- **Guarded AI:** a model drafts recovery procedures; they must pass validation, a rehearsal and human approval.
- **Learning from a weak draft:** an early draft switched off a stuck heater before entering safe mode. It passed every check, so the validator now rejects that order.
- **14 automated tests**, with CI on GitHub Actions.

## How it maps to the role
| Area | In this repo |
|---|---|
| Flight operations procedures | YAML procedures with preconditions, timeouts and aborts (`procedures/`, `runner/`) |
| Integration testing | Simulator, runner, faults and agent (`tests/`) |
| CI/CD | `.github/workflows/ci.yml` |
| Grafana dashboard generation | `dashboards/generate.py`, built from `sim/telemetry.yaml` |
| IDE tooling | YAML schema autocomplete in VS Code (with the YAML extension) |
| Agent orchestration | Diagnosis and drafting calls with feedback retries (`agent/`) |

## How it works
    telemetry -> diagnose -> draft -> validate -> rehearse on a copy -> human approval -> run
                               ^__________ rejected drafts retry (3 attempts)

The mission demo (`run_mission.py`) uses hand-written recovery procedures. The agent is run separately.

## Run it
Needs Python and Docker.

    pip install -r requirements.txt
    python -m pytest -v
    docker compose up --build        # http://localhost:3000, Dashboards, Mission Ops

Inject a fault (`1` = solar panel, `heater` = stuck heater):

    # Windows Command Prompt
    set FAULT=heater
    docker compose up --build

    # macOS / Linux
    FAULT=heater docker compose up --build

Agent demo (needs an Anthropic API key in `ANTHROPIC_API_KEY`):

    python -m agent.recovery_agent

## Limits
- The power and thermal model is a toy, with no comms delay, attitude dynamics or flight interfaces.
- Rehearsal uses the same model as the "real" spacecraft, so it cannot reveal errors in the model.
- The agent is told whether the heater is stuck. Real diagnosis would have to infer that from telemetry.
- Temperature and solar limits are only monitored during hold steps.
- This is a software simulation, not hardware-in-the-loop.

