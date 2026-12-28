"""Live demo: python run_mission.py [--fault] ; metrics on :8000."""
import argparse, logging, os, time
from prometheus_client import Gauge, start_http_server
from runner.engine import run
from runner.validator import load
from sim.spacecraft import Spacecraft

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
args = argparse.ArgumentParser()
args.add_argument("--fault", action="store_true")
args.add_argument("--delay", type=float, default=float(os.getenv("DELAY", "0.5")))
args = args.parse_args()

gauges = {n: Gauge(f"sc_{n}", n) for n in Spacecraft().telemetry()}

def publish(tlm):
    for name, value in tlm.items():
        gauges[name].set(value)
    time.sleep(args.delay)

start_http_server(8000)
while True:
    fault = os.getenv("FAULT")
    sc = Spacecraft(panel_fault=args.fault or fault == "1",
                    heater_stuck=fault == "heater")
    if not run(load("procedures/payload_pass.yaml"), sc, publish):
        if sc.heater_stuck:
            run(load("procedures/thermal_recovery.yaml"), sc, publish)
        else:
            sc.panel_fault = False  # simulated fix
            run(load("procedures/recovery.yaml"), sc, publish)
    time.sleep(10)
