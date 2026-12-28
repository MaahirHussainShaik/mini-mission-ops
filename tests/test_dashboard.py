import yaml
from dashboards.generate import build
from sim.spacecraft import Spacecraft

def test_every_telemetry_value_has_a_panel():
    spec = yaml.safe_load(open("sim/telemetry.yaml"))
    assert set(spec) == set(Spacecraft().telemetry())
    assert len(build(spec)["panels"]) == len(spec)
