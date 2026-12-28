# mini-mission-ops
A simplified simulation of spacecraft operations tooling: procedures as code, validated, rehearsed and monitored.

| The ad asks for | Where it is |
|---|---|
| Procedure tooling | `procedures/`, `runner/` |
| Integration tests | `tests/` |
| CI/CD | `.github/workflows/ci.yml` |
| Grafana dashboard generation | `dashboards/generate.py` |
| IDE tooling | schema autocomplete in `.vscode/` (needs the YAML extension) |

## Run
    docker compose up --build            # http://localhost:3000
    FAULT=1 docker compose up --build    # inject a solar panel fault

## Limits
Toy power and thermal model; no comms delay, attitude dynamics or real flight interfaces.
