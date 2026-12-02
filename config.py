OPEN   = "openai/gpt-oss-120b"
CLOSED = "claude-sonnet-5-5"

# Open field (user-requested): gpt-oss plus the NVIDIA model that is actually in the judged
# side-prize track, Nemotron 3.5 Super VL. Short label -> model id, plus role (open/closed).
NEMO_VL = "nvidia/Nemotron-3.5-Super-VL"   # the side-prize model under evaluation
CONTESTANTS = {
    "gpt-oss":      {"model": OPEN,    "role": "open"},
    "nemotron-vl":  {"model": NEMO_VL, "role": "open"},
    "claude":       {"model": CLOSED,  "role": "closed"},
}
GEN    = "deepseek-ai/DeepSeek-V4-Pro-0813"   # dataset generator (not a contestant)

# Three-judge panel (majority vote), three families, none a contestant or the generator.
JUDGES = [
    "NousResearch/Hermes-4-405B",             # Llama family
    "Qwen/Qwen3-30B-A3B-Instruct-2507",       # Qwen family (non-reasoning Instruct)
    "google/gemma-3-27b-it",                  # Google family
]
# Decision-relevant comparisons: the closed model vs each open model.
COMPARISONS = [("claude", "gpt-oss"), ("claude", "nemotron-vl")]

JUDGE  = "NousResearch/Hermes-4-405B"         # legacy single-judge (baseline scripts)
# NOTE: first choice zai-org/GLM-5.3 was a reasoning-only model that emitted NO parseable content
# even at 8000 tokens / 59s per call (all output went to hidden reasoning), producing 22/30 judge
# parse failures and zero usable signal. Switched to Hermes-4-405B (405B, direct JSON, ~3s/call)
# BEFORE any valid results existed, so the switch cannot be outcome-shopping. Recorded in report.md.
PRICE  = {
    # USD per 1M tokens (in, out)
    "openai/gpt-oss-120b": (0.15, 0.60),   # from brief
    "claude-sonnet-5-5":   (3.00, 15.00),  # ESTIMATE (Sonnet-class list price); flagged in report Limits
}
