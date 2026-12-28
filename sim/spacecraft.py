"""Deliberately simplified spacecraft power and thermal model."""
from dataclasses import dataclass

ORBIT_S, SUNLIT_S, CAPACITY_WH = 5400, 3500, 80.0
DRAW_W = {"safe": 15.0, "nominal": 35.0, "payload": 80.0}
MODE_CODE = {"safe": 0, "nominal": 1, "payload": 2}

@dataclass
class Spacecraft:
    mode: str = "nominal"
    charge: float = 90.0
    temp: float = 20.0
    t: int = 0
    panel_fault: bool = False
    heater_stuck: bool = False

    @property
    def solar_power(self) -> float:
        if self.t % ORBIT_S >= SUNLIT_S:
            return 0.0
        return 20.0 if self.panel_fault else 110.0

    def step(self, seconds: int = 10) -> None:
        for _ in range(seconds):
            net_w = self.solar_power - DRAW_W[self.mode]
            self.charge += net_w / 3600 / CAPACITY_WH * 100
            self.charge = min(100.0, max(0.0, self.charge))
            target = 10 + DRAW_W[self.mode] * 0.3 + (40 if self.heater_stuck else 0)
            self.temp += (target - self.temp) * 0.002
            self.t += 1

    def command(self, name: str) -> None:
        if name == "noop":
            return
        if name == "heater_off":
            self.heater_stuck = False
            return
        if not name.startswith("set_mode_"):
            raise ValueError(f"unknown command: {name}")
        mode = name.removeprefix("set_mode_")
        if mode not in DRAW_W:
            raise ValueError(f"unknown mode: {mode}")
        self.mode = mode

    def telemetry(self) -> dict:
        return {
            "battery_charge": round(self.charge, 2),
            "battery_temp": round(self.temp, 2),
            "solar_power": self.solar_power,
            "power_draw": DRAW_W[self.mode],
            "mode_code": MODE_CODE[self.mode],
        }
