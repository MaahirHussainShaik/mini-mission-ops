# mini-mission-ops

Spacecraft operations tooling on a simulated satellite: procedures as code, checked before they run, monitored live, with AI-drafted recovery behind safety gates.

**Simulate a fault, detect it, make the spacecraft safe, recover, and show it on a dashboard.**

![Mission Ops dashboard during a solar fault](docs/images/1-dashboard.png)

## Why I built it
Operations teams have to run more spacecraft without adding risk. This project explores one question: how much of fault response can be automated while a human stays in control?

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

## Architecture
```mermaid
flowchart LR
  T[telemetry.yaml] --> G[Dashboard generator] --> F[Grafana]
  S[Simulator] -->|metrics| P[Prometheus] --> F
  Y[YAML procedures] --> V[Validator] --> R[Runner]
  R <-->|commands and telemetry| S
```

### Agent-drafted recovery
```mermaid
flowchart LR
  A[Telemetry] --> B[Diagnose] --> C[Draft] --> D{Valid?}
  D -->|no| C
  D -->|yes| E{Rehearsal on a copy}
  E -->|fail| C
  E -->|pass| H{Human approves?} -->|yes| X[Run]
```
Drafting stops after 3 attempts and escalates to an operator.

The mission demo (`run_mission.py`) uses hand-written recovery procedures. The agent is run separately.

## Fault scenarios

### Stuck heater
| Battery temperature: 45.5 °C | Mode at the same time: 0 (safe) |
|---|---|
| ![Temperature above the limit](docs/images/2-heater-temp.png) | ![Safe mode](docs/images/3-heater-mode.png) |

### Solar panel degradation

| Solar power | Mode at the same time |
|---|---|
| **110 W** at 21:54:15 ![Solar at 110 W](docs/images/4-solar-110.png) | **Safe** ![Mode 0](docs/images/5-solar-110-mode.png) |
| **20 W** at 21:57:15 ![Solar at 20 W](docs/images/6-solar-20.png) | **Still in payload** ![Mode 2](docs/images/7-solar-20-mode.png) |

The second row shows the weakness: power had dropped, but the payload was still running.

Log of the abort:

    ERROR ABORT monitor-payload: limit broken during hold
    {'battery_charge': 74.79, 'solar_power': 20.0, 'mode_code': 2, ...}

It now checks solar power while sunlit and aborts after 10 simulated seconds.

## A procedure drafted by the agent
From a real run, approved by me:

```yaml
name: battery_overtemperature_recovery
steps:
- id: enter_safe_mode
  command: set_mode_safe
  expect: {field: mode_code, op: ==, value: 0}
  timeout_s: 30
  on_fail: set_mode_safe
- id: disable_stuck_heater_and_cool
  command: heater_off
  require: {field: mode_code, op: ==, value: 0}
  expect: {field: battery_temp, op: <=, value: 30}
  timeout_s: 7200
  on_fail: set_mode_safe
```

## The safety gates in action

**Rehearsal rejected two drafts.** The third passed, I approved it, and it recovered the simulated spacecraft.

    ABORT wait_for_battery_to_cool: battery over temperature (45.38)
    draft 1 rejected: ['rehearsal did not recover the spacecraft']
    ABORT allow_battery_to_cool: battery over temperature (45.38)
    draft 2 rejected: ['rehearsal did not recover the spacecraft']
    ...
    Run this procedure? (yes/no) yes
    Recovered

**I rejected a draft that passed the automated checks.** Its heater step was satisfied at 46 °C or below, which is above the 45 °C limit, so it confirmed nothing.

    - id: disable_stuck_heater
      command: heater_off
      expect: {field: battery_temp, op: <=, value: 46}
    ...
    Run this procedure? (yes/no) no

## Design decisions
| Decision | Reason |
|---|---|
| Procedures are data (YAML), not scripts | They can be reviewed and checked before running |
| Validation happens before execution | A bad procedure sends no commands |
| Every step must name an abort action | A failure has a defined safe response |
| Telemetry limits live in one file | Dashboards and the temperature limit share it |
| Tests use a fake model | CI needs no API key and gives repeatable results |
| A person approves agent drafts | Passing checks does not prove a plan is sensible |

## What is tested
| Area | Checks |
|---|---|
| Simulator | Charging, fault drain, unknown commands |
| Procedures | Schema validity, payload guard, heater step order |
| Runner | Normal pass, both fault recoveries, early detection |
| Dashboard | Every telemetry value has a panel |
| Agent | A bad draft is rejected, and rehearsal leaves the original untouched |

## Project layout
    sim/          spacecraft model and telemetry definitions
    procedures/   YAML procedures and JSON schema
    runner/       validator and execution engine
    agent/        diagnosis and recovery drafting
    dashboards/   Grafana dashboard generator
    monitoring/   Prometheus and Grafana configuration
    tests/        automated tests
    docs/         anomaly report and screenshots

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

## What I would do next
- Reject recovery checks that are looser than the telemetry limits.
- Let recovery steps wait while hot, provided the temperature is falling. Today any hold above 45 °C aborts.
- Monitor limits during every step, including waits.
- Infer a stuck heater from the temperature trend.
- Add Grafana alerts.
