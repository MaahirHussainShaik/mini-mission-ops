"""Two LLM agents propose a recovery; code and a human decide if it runs."""
import copy, json, os
import yaml
from runner.engine import run
from runner.validator import SCHEMA, validate
from sim.spacecraft import Spacecraft

DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")


def openai_llm(prompt: str, model: str = DEFAULT_MODEL) -> str:
    from openai import OpenAI

    client = OpenAI()
    resp = client.responses.create(
        model=model,
        max_output_tokens=4000,
        input=prompt,
    )
    return resp.output_text or ""


def propose(sc, llm=openai_llm, attempts=3):
    state = {**sc.telemetry(), "heater_stuck": sc.heater_stuck}
    diagnosis = llm(f"Diagnose this spacecraft fault in two sentences: {state}")
    feedback = ""
    for n in range(1, attempts + 1):
        text = llm(
            f"Write a recovery procedure as YAML only.\nDiagnosis: {diagnosis}\n"
            f"Telemetry: {state}\nJSON schema: {json.dumps(SCHEMA)}\n"
            "Always run set_mode_safe BEFORE heater_off. "
            "heater_off clears a stuck heater. End in safe mode with "
            f"battery_temp <= 30.\n{feedback}"
        )
        try:
            cleaned = text.replace("```yaml", "").replace("```", "").strip()
            proc = yaml.safe_load(cleaned)
            errors = validate(proc)
        except yaml.YAMLError as e:
            errors = [str(e)]
        if not errors:
            twin = copy.deepcopy(sc)  # rehearse on a copy
            if (
                run(proc, twin)
                and twin.mode == "safe"
                and not twin.heater_stuck
                and twin.temp <= 30
            ):
                return proc
            errors = ["rehearsal did not recover the spacecraft"]
        print(f"draft {n} rejected: {errors}")
        feedback = f"Your last draft was rejected: {errors}"
    return None


if __name__ == "__main__":
    sc = Spacecraft(mode="safe", temp=46, heater_stuck=True)
    proc = propose(sc)
    if proc is None:
        print("No safe procedure found. Escalate to an operator.")
    else:
        print(yaml.safe_dump(proc, sort_keys=False))
        if input("Run this procedure? (yes/no) ") == "yes":
            print("Recovered" if run(proc, sc) else "Failed")