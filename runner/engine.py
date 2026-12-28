"""Runs a validated procedure, aborting to safe mode on any failure."""
import logging, operator
import yaml
from pathlib import Path
from runner.validator import validate

OPS = {">=": operator.ge, "<=": operator.le, "==": operator.eq}
MAX_TEMP = yaml.safe_load((Path(__file__).parents[1] / "sim/telemetry.yaml").read_text())["battery_temp"]["high"]
log = logging.getLogger("runner")

def check(cond: dict, tlm: dict) -> bool:
    return OPS[cond["op"]](tlm[cond["field"]], cond["value"])

def run(proc: dict, sc, on_tick=lambda tlm: None, tick: int = 10) -> bool:
    if errors := validate(proc):
        raise ValueError(errors)

    def advance():
        sc.step(tick)
        on_tick(sc.telemetry())

    def abort(step, reason):
        log.error("ABORT %s: %s %s", step["id"], reason, sc.telemetry())
        sc.command(step["on_fail"])
        on_tick(sc.telemetry())
        return False

    for step in proc["steps"]:
        if "require" in step and not check(step["require"], sc.telemetry()):
            return abort(step, "precondition failed")
        log.info("t=%s step=%s command=%s", sc.t, step["id"], step["command"])
        sc.command(step["command"])
        for _ in range(0, step.get("hold_s", 0), tick):
            advance()
            if sc.telemetry()["battery_temp"] > MAX_TEMP:
                return abort(step, "battery over temperature")
            if not check(step["expect"], sc.telemetry()):
                return abort(step, "limit broken during hold")
        waited = 0
        while not check(step["expect"], sc.telemetry()):
            if waited >= step["timeout_s"]:
                return abort(step, "timeout")
            advance()
            waited += tick
    log.info("COMPLETE %s", proc["name"])
    return True
