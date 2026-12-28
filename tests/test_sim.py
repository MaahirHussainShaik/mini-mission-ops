import pytest
from sim.spacecraft import Spacecraft

def test_charges_in_sunlight():
    sc = Spacecraft(charge=50)
    sc.step(600)
    assert sc.charge > 50

def test_panel_fault_drains_battery():
    sc = Spacecraft(mode="payload", panel_fault=True)
    sc.step(600)
    assert sc.charge < 90

def test_unknown_command_rejected():
    with pytest.raises(ValueError):
        Spacecraft().command("self_destruct")
