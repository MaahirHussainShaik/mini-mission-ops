"""Static checks that run before a procedure can be executed."""
import json, sys
from pathlib import Path
import glob
import yaml
from jsonschema import Draft202012Validator

SCHEMA = json.loads((Path(__file__).parents[1] / "procedures/schema.json").read_text())

def validate(proc: dict) -> list[str]:
    errors = [f"{'/'.join(map(str, e.path))}: {e.message}"
              for e in Draft202012Validator(SCHEMA).iter_errors(proc)]
    if errors:
        return errors
    ids = [s["id"] for s in proc["steps"]]
    if len(ids) != len(set(ids)):
        errors.append("step ids must be unique")
    for s in proc["steps"]:
        guard = s.get("require", {})
        guarded = (guard.get("field") == "battery_charge"
                   and guard.get("op") == ">=" and guard.get("value", 0) >= 50)
        if s["command"] == "set_mode_payload" and not guarded:
            errors.append(f"{s['id']}: payload needs battery_charge >= 50 guard")

    seen_safe_mode = False
    for i, step in enumerate(proc.get("steps", []), start=1):
        cmd = step.get("command")
        if cmd == "set_mode_safe":
            seen_safe_mode = True
        elif cmd == "heater_off" and not seen_safe_mode:
            errors.append(
                f"step {i} ({step.get('id', 'unknown')}): "
                "heater_off must not run before set_mode_safe"
            )
    return errors

def load(path: str) -> dict:
    return yaml.safe_load(Path(path).read_text())

if __name__ == "__main__":
    failed = False
    paths = [p for arg in sys.argv[1:] for p in (glob.glob(arg) or [arg])]
    for path in paths:
        errors = validate(load(path))
        failed |= bool(errors)
        print(path, "OK" if not errors else errors)
    sys.exit(1 if failed else 0)