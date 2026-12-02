# NVIDIA Nemotron bounty — sensitivity gate for EU telehealth

**What Nemotron does in our agent.**
`Nemotron-3.5-Super-VL` is our agent's multimodal, EU-resident document brain. The product is a
sensitivity gate for a Berlin telehealth company: every staff request passes a gate that labels it
`sensitive`/`ok` (for EU data-residency + an audit log). Much of the real work arrives as **images**
— scanned sick notes (AU-Bescheinigungen), ID scans, insurance cards, lab results, handwritten
reception notes, Slack/Gmail screenshots. Nemotron-VL does two jobs on those images directly:
(1) runs the **sensitivity gate on the scan itself** (a scanned patient record is sensitive), and
(2) **extracts the structured fields** from it — end-to-end, inside the EU, with no external OCR.

**Why it matters.**
The gate's whole premise is that sensitive data must not leave the EU. A closed multimodal model
(Claude) *can* read the scans — but reading them there means shipping a patient's scanned record to
a US API, which defeats the gate. Our text gate (gpt-oss-120b) can't take images at all.
**Nemotron-VL is the only option that is multimodal *and* open *and* EU-resident/self-hostable — the
model you are actually allowed to send a sensitive scan to.** And it earns its place on measured
quality, not just residency:
- **Best gate of three:** 100% recall, 0% false-block on a 60-case set (25 sensitive / 25 lookalike
  / 10 plain); the closed model (Claude) was the only gate that let a real private key through.
- **On document images:** 93–100% field extraction and 6/6 gate-on-image, on both clean and
  realistically degraded scans (paper texture, ±2° skew, JPEG artifacts, letterhead) — matching
  Claude's vision quality while keeping the data in-EU. gpt-oss = N/A (text-only).

**How we are maximizing its capabilities.**
- **Honest, rigorous evaluation.** We ran Nemotron-VL blind against gpt-oss and Claude with a
  3-model judge panel (A/B-swapped, ties on disagreement) across 100 work tasks + the 60-case gate
  set + an image slice — and we report where it *doesn't* win (text-answer quality is at parity, not
  ahead) rather than cherry-picking.
- **Diagnosed its real bottleneck with numbers.** It over-reasons — ~1,200 hidden reasoning tokens
  for a ~12-token gate answer — the Nebius serverless endpoint exposes no working reasoning toggle,
  and that causes occasional budget-exhaustion empties. We also ran an ablation showing you should
  *not* render text-you-already-have into an image (strictly lossy); image input is a capability for
  image-native data, not a quality upgrade.
- **An NVIDIA-native optimization plan, measured.** Self-host via **NeMo / NIM** with
  **FP8/NVFP4 quantization + guided-JSON decoding + prompt caching** to cut cost/latency the
  serverless path can't; and specialize with **LoRA/QLoRA** following NVIDIA's own
  `Nemotron-3.5-Super-VL` AutoModel recipe (scanned-document → structured extraction — the CORD-v2
  analog, our exact use case) as **one base with hot-swappable adapters** (gate / extraction /
  vision). Training data and a held-out eval are prepared and ready to launch on an 8×H100 node;
  targeted lift is fewer empties, lower token cost, and closing the hard-task gaps.
- **Net:** Nemotron-VL is the component that makes the compliance promise real for image-native data
  — the one model that reads sensitive documents *and* classifies them without the data ever leaving
  the EU.

---
_Honesty flags:_ the LoRA fine-tune is **prepared, not yet run** (needs the GPU node); the best-gate
and image numbers are from synthetic smoke-test sets (strong and consistent, not a benchmark).
Proof: `report.md` (PHohase 2 + Image sections), `results/gate_*.jsonl`, `results/image_eval.jsonl`,
`data/images_docs/*.jpg`, `FINETUNE_RUNBOOK.md`.
