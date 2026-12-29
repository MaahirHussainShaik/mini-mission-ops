from pathlib import Path
import pytest
from runner.engine import run
from runner.validator import load, validate
from sim.spacecraft import Spacecraft

@pytest.mark.parametrize("path", sorted(map(str, Path("procedures").glob("*.yaml"))))
def test_procedures_are_valid(path):
    assert validate(load(path)) == []

def test_unguarded_payload_rejected():
    proc = load("procedures/payload_pass.yaml")
    del proc["steps"][0]["require"]
    assert any("guard" in e for e in validate(proc))

def test_nominal_pass_completes():
    sc = Spacecraft()
    assert run(load("procedures/payload_pass.yaml"), sc)
    assert sc.mode == "nominal"

def test_fault_aborts_to_safe_then_recovers():
    sc = Spacecraft(panel_fault=True)
    assert not run(load("procedures/payload_pass.yaml"), sc)
    assert sc.mode == "safe"
    sc.panel_fault = False
    assert run(load("procedures/recovery.yaml"), sc)
def test_stuck_heater_aborts_then_recovers():
    sc = Spacecraft(heater_stuck=True)
    assert not run(load("procedures/payload_pass.yaml"), sc)
    assert sc.mode == "safe"
    assert run(load("procedures/thermal_recovery.yaml"), sc)
    assert not sc.heater_stuck
def test_panel_fault_detected_early():
    sc = Spacecraft(panel_fault=True)
    assert not run(load("procedures/payload_pass.yaml"), sc)
    assert sc.t == 10
