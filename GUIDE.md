# Build guide
Unzip, `cd mini-mission-ops`, then:

    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    git init -b main

Create an empty public repo on GitHub, then `git remote add origin <url>`.
Before each commit: read every line, change what you would do differently, run the check.

| # | Check | Commit |
|---|---|---|
| 1 | `python -m pytest tests/test_sim.py` | `git add .gitignore requirements.txt pytest.ini sim tests/test_sim.py .github` / `git commit -m "Add spacecraft simulator, tests and CI"` / `git push -u origin main` |
| 2 | `python -m runner.validator procedures/*.yaml` | `git add procedures runner/__init__.py runner/validator.py .vscode` / `git commit -m "Add procedure schema and safety validator"` |
| 3 | `python -m pytest` (skip the dashboard test: `--ignore=tests/test_dashboard.py`) | `git add runner/engine.py tests/test_procedures.py` / `git commit -m "Add procedure runner with safe-mode abort"` |
| 4 | `docker compose up --build` | `git add dashboards tests/test_dashboard.py run_mission.py Dockerfile docker-compose.yml monitoring` / `git commit -m "Generate Grafana dashboards from telemetry definitions"` |
| 5 | Fill in the anomaly report from a `FAULT=1` run (`docker compose logs sim`) | `git add README.md docs` / `git commit -m "Add README and anomaly report"` / `git push` |

Do not commit this guide. After each push, check the Actions tab is green.

## Make it yours (do at least one)
- Add a battery temperature guard to the validator, with a test.
- Add a second fault (e.g. stuck heater) and a recovery procedure.

## Demo (60-90 s)
Green CI, a bad procedure being rejected, then the fault run on Grafana.
