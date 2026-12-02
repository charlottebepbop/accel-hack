"""Stand-in for gate.py while it is being written. Used when GATE=fake."""


def gate(text: str) -> dict:
    label = "sensitive" if ("Patient" in text or "Bewohner" in text) else "ok"
    return {"label": label, "prompt_tokens": 0, "completion_tokens": 0}
