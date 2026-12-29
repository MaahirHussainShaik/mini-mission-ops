from pathlib import Path
from agent.recovery_agent import propose
from sim.spacecraft import Spacecraft

def test_bad_draft_rejected_then_good_one_accepted():
    good = Path("procedures/thermal_recovery.yaml").read_text()
    replies = iter(["diagnosis", "name: x\nsteps: []", good])
    sc = Spacecraft(mode="safe", temp=46, heater_stuck=True)
    assert propose(sc, llm=lambda _: next(replies))
    assert sc.heater_stuck  # only the copy was changed