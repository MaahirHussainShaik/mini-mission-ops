# Anomaly report (simulated faults)

Both faults were injected deliberately during a payload pass.

## 1. Solar panel degradation
**Event:** solar output fell from 110 W to 20 W.

| | First version | Improved |
|---|---|---|
| Detection rule | Battery charge below 75% | Solar below 50 W while sunlit |
| Detected at | t = 730 s | t = 10 s |
| Charge at detection | 74.79% | Not yet drained significantly |

**Response:** abort to safe mode, then recharge to at least 80%. The panel repair is simulated in code.

**Lesson:** monitor the cause, not only its effect.

![Solar power during the fault](images/solar-power.png)

*First version: charge drains before the abort.*

## 2. Stuck heater
**Event:** heater stuck on, raising battery temperature.

**Detection:** temperature above the 45 °C limit (45.5 °C on Grafana).

![Temperature at detection](images/heater-temp.png)
![Spacecraft in safe mode](images/heater-mode.png)

**Response:** abort to safe mode, send `heater_off`, wait until temperature is 30 °C or below.

**Lesson:** safe mode alone does not clear this fault.

## 3. Weak AI-drafted procedure
**Event:** a draft sent `heater_off` before entering safe mode. It passed validation and rehearsal, and was approved.

**Cause:** no rule enforced the order of steps.

**Fix:** the validator now rejects `heater_off` before `set_mode_safe`, with a test. The next run shown to the operator entered safe mode first.

## 4. Later agent runs
**Rehearsal:** two drafts tripped the over-temperature abort and were rejected. The third passed, was approved and recovered the simulated spacecraft.

**Human review:** another draft passed the automated checks but accepted a temperature of 46 °C, above the 45 °C limit. I rejected it.

**Lesson:** the validator should reject checks looser than the telemetry limits.

## Next improvements
- Keep monitoring limits during every step, including waits.
- Infer a stuck heater from the temperature trend instead of a direct flag.
- Add alerts to the Grafana dashboard.