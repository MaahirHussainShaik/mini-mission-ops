"""Builds a Grafana dashboard from sim/telemetry.yaml."""
import json
from pathlib import Path
import yaml

def build(telemetry: dict) -> dict:
    panels = []
    for i, (name, spec) in enumerate(telemetry.items()):
        panels.append({
            "id": i + 1, "title": f"{name} ({spec['unit']})", "type": "timeseries",
            "datasource": {"type": "prometheus", "uid": "prom"},
            "gridPos": {"h": 8, "w": 12, "x": 12 * (i % 2), "y": 8 * (i // 2)},
            "targets": [{"refId": "A", "expr": f"sc_{name}"}],
            "fieldConfig": {"defaults": {
                "min": spec["low"], "max": spec["high"]}, "overrides": []},
        })
    return {"uid": "mission", "title": "Mission Ops", "refresh": "5s",
            "time": {"from": "now-5m", "to": "now"}, "panels": panels}

if __name__ == "__main__":
    out = Path("monitoring/generated")
    out.mkdir(parents=True, exist_ok=True)
    spec = yaml.safe_load(Path("sim/telemetry.yaml").read_text())
    (out / "mission.json").write_text(json.dumps(build(spec), indent=2))
