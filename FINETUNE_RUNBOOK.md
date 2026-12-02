# Nemotron-3.5-Super-VL — fine-tune runbook (side-prize track)

**Goal:** a LoRA adapter that (1) extracts structured fields from scanned telehealth document images
and (2) runs the sensitivity gate on images — then serve it in-EU. Base model is locked to
`nvidia/Nemotron-3.5-Super-VL` (121B hybrid Mamba+Attention MoE VLM).

## Can we use Nebius / NVIDIA directly? Yes — division of labor

| Platform | Role | Notes |
|---|---|---|
| **NVIDIA NeMo AutoModel** | the **fine-tune recipe** | Ships an end-to-end recipe for Nemotron-3.5-Super-VL image→structured-data LoRA (receipt/CORD-v2 example). LoRA on a single 8-GPU node, vision tower excluded, 177M trainable (0.15%). Swap their dataset for ours. |
| **Nebius Token Factory / GPU clusters** | the **GPUs + serving** | Rent an 8×H100 node for the LoRA run; afterwards Token Factory can **deploy your own fine-tuned checkpoint** (per-token, in-EU). Serves Nemotron VL for inference today. |
| **NeMo Customizer** | managed microservice (optional) | Supports LoRA SFT; documented example is the *text* Lightning model, VL support unconfirmed — verify before relying on it. |

**Not found:** a confirmed one-click SaaS "upload JSONL → VL fine-tune" on either platform. Nebius
mentions "serverless fine-tuning" but not confirmed for VLMs. So the real path is **NeMo AutoModel
LoRA recipe on rented GPUs**, then deploy the adapter on Nebius.

**Why it does not finish in a 1-hour slot:** provisioning the 8-GPU node + pulling the 121B BF16
weights + the run is > 1h, even though LoRA training itself is short. Submit it and let it run.

## What is already prepared in this repo
- `data/finetune/train.jsonl` (82) + `val.jsonl` (9) — starter set from ground-truth data:
  text-gate pairs (from labeled cases) + image extraction + gate-on-image pairs.
- `data/images/*.png` — rendered synthetic documents.
- `image_eval.py` — the held-out capability eval (field extraction 93%, gate-on-image 6/6 on base).
- **Format note:** NeMo AutoModel expects its own image+annotation dataset schema (CORD-style). Our
  JSONL (`{"images": [...], "messages": [...]}`) is close; map it to the recipe's expected columns.

## Steps
1. **Provision** an 8×H100 (80G) node on Nebius GPU clusters (or DGX Cloud).
2. **Data:** expand `data/finetune/train.jsonl` with the GEN pipeline (more doc types, more field
   variety; several hundred image+annotation pairs), then convert to the NeMo AutoModel schema.
3. **Train:** follow NVIDIA's Nemotron-3.5-Super-VL AutoModel LoRA recipe
   (docs.nvidia.com/nemo/automodel → recipes → nemotron-3-5-super-vl). BF16 checkpoint; vision tower
   frozen; LoRA rank/alpha per recipe. ~177M trainable params → short once the node is warm.
4. **Deploy** the merged/adapter checkpoint on Nebius Token Factory (in-EU, per-token).
5. **Measure lift (held-out):** re-run `image_eval.py` (extraction + gate-on-image) and the Phase-1
   panel / Phase-2 gate against the adapter vs the base. Report deltas.

## Efficiency levers to bake in (serverless endpoint won't expose reasoning control)
- Train a **concision** behavior so the model stops over-reasoning (base bills ~300 tok for a
  12-token gate answer with no working off-switch on serverless).
- Serve **quantized (FP8/NVFP4 NIM)** + **guided JSON decoding** + **prompt-cache** the long gate
  system prompt.
- One base + **hot-swappable LoRA adapters** (gate / extraction / vision) from one NIM.

## Sources
- NeMo AutoModel — Nemotron 3.5 Super VL recipe: https://docs.nvidia.com/nemo/automodel/recipes-e2e-examples/nemotron-3-5-super-vl
- Nebius Token Factory — Nemotron: https://nebius.com/services/token-factory/nemotron
- Nebius vision fine-tuning (GPU clusters): https://nebius.com/solutions/vision
- NeMo Customizer (LoRA): https://docs.nvidia.com/nemo/microservices/latest/customizer/index.html
