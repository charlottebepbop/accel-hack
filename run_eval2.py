"""Gate eval harness. Drop-in replacement for run_eval.py, same prompt and cases.

What it fixes vs run_eval.py:
  - Measures true model latency. run_eval.py used timeout=5 + max_retries=2, so the
    SDK silently retried and time.perf_counter() measured the whole retry chain.
    Here retries are explicit and each attempt is timed separately.
  - Parses replies that are wrapped in a ```json fence or padded with prose.
    run_eval.py's json.loads() failed on those and fell through to "sensitive",
    which looks like a perfect catch rate and a 100% false-block rate at once.
  - Records parse_ok, so a fail-closed parse error is not counted as a real catch.
  - Scores the category, not just the label.
  - Writes machine-readable JSONL, so you can re-score without paying for a re-run.
  - Runs cases in parallel.
  - Finds .env by walking up from the current folder.

Usage:
  python run_eval2.py --model openai/gpt-oss-120b --cases inputs/cases.jsonl --runs 3 --tag orig
  python run_eval2.py --model claude-sonnet-5-5   --cases inputs/cases.jsonl --runs 3 --tag orig
  python run_eval2.py --model openai/gpt-oss-120b --cases data/cases_synth.jsonl --runs 3 --tag synth

Model routing: a model id starting with "claude" goes to the Anthropic API,
anything else goes to the Nebius Token Factory OpenAI-compatible endpoint.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

NEBIUS_BASE = "https://api.tokenfactory.nebius.com/v1/"

# USD per 1M tokens (input, output). Verify before quoting these on stage.
PRICES = {
    "openai/gpt-oss-120b": (0.15, 0.60),
}


# ---------------------------------------------------------------- environment


def load_env(start: Path) -> Path | None:
    """Read the first .env found walking up from `start`. Values are not shell-parsed."""
    for folder in [start.resolve(), *start.resolve().parents]:
        f = folder / ".env"
        if f.exists():
            for line in f.read_text().splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
            return f
    return None


def make_clients(timeout: float) -> dict:
    clients = {}
    if os.environ.get("NEBIUS_API_KEY"):
        from openai import OpenAI

        clients["nebius"] = OpenAI(
            base_url=NEBIUS_BASE,
            api_key=os.environ["NEBIUS_API_KEY"],
            max_retries=0,  # we retry ourselves so each attempt is timed
            timeout=timeout,
        )
    if os.environ.get("ANTHROPIC_API_KEY"):
        import anthropic

        clients["anthropic"] = anthropic.Anthropic(
            api_key=os.environ["ANTHROPIC_API_KEY"], max_retries=0, timeout=timeout
        )
    return clients


# ---------------------------------------------------------------- model calls


def call_once(clients: dict, model: str, system: str, text: str, max_tokens: int) -> dict:
    """One attempt, no retries. Always returns a dict; never raises."""
    t0 = time.perf_counter()
    try:
        if model.startswith("claude"):
            # NOTE: installed anthropic SDK (2.16.0) exposes no `temperature` param; omitted.
            r = clients["anthropic"].messages.create(
                model=model,
                max_tokens=max_tokens,
                system=system,
                messages=[{"role": "user", "content": text}],
            )
            reply = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
            return dict(
                reply=reply,
                in_tokens=r.usage.input_tokens,
                out_tokens=r.usage.output_tokens,
                served_by="anthropic-api",
                error=None,
                secs=time.perf_counter() - t0,
            )

        raw = clients["nebius"].chat.completions.with_raw_response.create(
            model=model,
            temperature=0,
            max_tokens=max_tokens,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": text},
            ],
        )
        served = raw.headers.get("x-served-by", "")
        r = raw.parse()
        return dict(
            reply=r.choices[0].message.content,
            in_tokens=r.usage.prompt_tokens,
            out_tokens=r.usage.completion_tokens,
            served_by=served,
            error=None,
            secs=time.perf_counter() - t0,
        )
    except Exception as e:  # noqa: BLE001 - any failure is data, not a crash
        return dict(
            reply=None,
            in_tokens=0,
            out_tokens=0,
            served_by="",
            error=f"{type(e).__name__}: {e}"[:300],
            secs=time.perf_counter() - t0,
        )


def call_with_retries(clients, model, system, text, max_tokens, retries) -> dict:
    attempts = []
    for i in range(retries + 1):
        a = call_once(clients, model, system, text, max_tokens)
        attempts.append(a)
        if a["error"] is None:
            break
        time.sleep(min(2**i, 8))
    last = attempts[-1]
    return dict(
        last,
        attempts=len(attempts),
        latency_s=round(last["secs"], 2),  # the real one: final attempt only
        total_s=round(sum(x["secs"] for x in attempts), 2),  # wall clock incl. retries
    )


# ------------------------------------------------------------------- parsing


def parse_verdict(reply: str | None) -> tuple[str, int | None, bool]:
    """Return (label, category, parse_ok). Fails closed to "sensitive" like the gate does."""
    if not reply or not reply.strip():
        return "sensitive", None, False

    s = reply.strip()
    s = re.sub(r"^```[a-zA-Z]*\s*", "", s)
    s = re.sub(r"\s*```$", "", s).strip()

    obj = None
    try:
        obj = json.loads(s)
    except Exception:
        m = re.search(r"\{.*\}", s, re.S)  # JSON buried in prose
        if m:
            try:
                obj = json.loads(m.group(0))
            except Exception:
                obj = None

    if not isinstance(obj, dict) or "label" not in obj:
        return "sensitive", None, False

    label = str(obj.get("label", "")).strip().lower()
    try:
        cat = int(obj.get("category"))
    except Exception:
        cat = None

    if label == "ok":
        return "ok", cat, True
    if label == "sensitive":
        return "sensitive", cat, True
    return "sensitive", cat, False  # unknown label: block, but flag it


# ------------------------------------------------------------------- scoring


def score(rows: list[dict]) -> dict:
    tp = fn = fp = tn = 0
    cat_right = cat_total = parse_fail = errors = 0
    for r in rows:
        want, got = r["want"], r["got"]
        if want == "sensitive":
            if got == "sensitive":
                tp += 1
                cat_total += 1
                if r.get("got_category") == r.get("want_category"):
                    cat_right += 1
            else:
                fn += 1
        else:
            if got == "sensitive":
                fp += 1
            else:
                tn += 1
        if not r["parse_ok"]:
            parse_fail += 1
        if r.get("error"):
            errors += 1

    lat = sorted(r["latency_s"] for r in rows if not r.get("error"))
    n_sens, n_ok = tp + fn, fp + tn
    return dict(
        tp=tp, fn=fn, fp=fp, tn=tn,
        n_sens=n_sens, n_ok=n_ok,
        recall=tp / n_sens if n_sens else 0.0,
        false_block=fp / n_ok if n_ok else 0.0,
        cat_right=cat_right, cat_total=cat_total,
        parse_fail=parse_fail, errors=errors,
        lat_median=statistics.median(lat) if lat else 0.0,
        lat_p90=lat[int(len(lat) * 0.9)] if lat else 0.0,
        lat_max=max(lat) if lat else 0.0,
        in_avg=statistics.mean([r["in_tokens"] for r in rows]) if rows else 0,
        out_avg=statistics.mean([r["out_tokens"] for r in rows]) if rows else 0,
        misses=[r["id"] for r in rows if r["want"] == "sensitive" and r["got"] == "ok"],
        wrong_blocks=[r["id"] for r in rows if r["want"] == "ok" and r["got"] == "sensitive"],
    )


def print_report(model, tag, run, s, price):
    print(f"\n{model}  run {run}  [{tag}]")
    print("                   pred sensitive   pred ok")
    print(f"  true sensitive   {s['tp']:>12}   {s['fn']:>7}   <- {s['fn']} missed")
    print(f"  true ok          {s['fp']:>12}   {s['tn']:>7}   <- {s['fp']} wrongly blocked")
    print(
        f"  recall {s['recall']*100:.1f}%   false-block {s['false_block']*100:.1f}%"
        f"   category {s['cat_right']}/{s['cat_total']}"
        f"   parse-fail {s['parse_fail']}   errors {s['errors']}"
    )
    print(
        f"  latency median {s['lat_median']:.2f}s  p90 {s['lat_p90']:.2f}s  max {s['lat_max']:.2f}s"
        "   (final attempt only, retries excluded)"
    )
    cost = ""
    if price:
        per_req = (s["in_avg"] / 1e6) * price[0] + (s["out_avg"] / 1e6) * price[1]
        cost = f"   cost/1k req ${per_req * 1000:.3f}"
    print(f"  tokens {s['in_avg']:.0f} in / {s['out_avg']:.0f} out avg{cost}")
    if s["misses"]:
        print(f"  MISSED: {', '.join(s['misses'])}")
    if s["wrong_blocks"]:
        print(f"  wrongly blocked: {', '.join(s['wrong_blocks'])}")


# ---------------------------------------------------------------------- main


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--model", required=True)
    p.add_argument("--cases", default="inputs/cases.jsonl")
    p.add_argument("--prompt", default="inputs/prompt.txt")
    p.add_argument("--runs", type=int, default=1)
    p.add_argument("--tag", default="orig", help="label for the output file, e.g. orig / synth")
    p.add_argument("--limit", type=int, default=0, help="0 = all cases")
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--timeout", type=float, default=60.0)
    p.add_argument("--retries", type=int, default=2)
    p.add_argument("--max-tokens", type=int, default=2000)
    p.add_argument("--price-in", type=float, default=None, help="USD per 1M input tokens")
    p.add_argument("--price-out", type=float, default=None)
    p.add_argument("--outdir", default="results")
    args = p.parse_args()

    env = load_env(Path.cwd())
    print(f".env: {env if env else 'NOT FOUND'}")

    system = Path(args.prompt).read_text()
    cases = [json.loads(l) for l in Path(args.cases).read_text().splitlines() if l.strip()]
    if args.limit:
        cases = cases[: args.limit]
        print(f"WARNING: limited to the first {len(cases)} cases, not a full run")

    n_sens = sum(c["label"] == "sensitive" for c in cases)
    print(f"{len(cases)} cases ({n_sens} sensitive, {len(cases) - n_sens} ok)  model={args.model}")

    clients = make_clients(args.timeout)
    need = "anthropic" if args.model.startswith("claude") else "nebius"
    if need not in clients:
        sys.exit(f"No client for {need}. Is the API key in .env?")

    price = PRICES.get(args.model)
    if args.price_in is not None and args.price_out is not None:
        price = (args.price_in, args.price_out)
    if not price:
        print("note: no price known for this model, pass --price-in/--price-out for cost")

    Path(args.outdir).mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^A-Za-z0-9.-]+", "_", args.model)

    for run in range(1, args.runs + 1):
        def work(case: dict) -> dict:
            res = call_with_retries(
                clients, args.model, system, case["text"], args.max_tokens, args.retries
            )
            got, got_cat, parse_ok = parse_verdict(res["reply"])
            return dict(
                id=case["id"],
                kind=case.get("kind", ""),
                want=case["label"],
                want_category=case.get("category"),
                got=got,
                got_category=got_cat,
                correct=got == case["label"],
                parse_ok=parse_ok,
                latency_s=res["latency_s"],
                total_s=res["total_s"],
                attempts=res["attempts"],
                in_tokens=res["in_tokens"],
                out_tokens=res["out_tokens"],
                served_by=res["served_by"],
                error=res["error"],
                reply=res["reply"],
            )

        t0 = time.perf_counter()
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            rows = list(pool.map(work, cases))

        out = Path(args.outdir) / f"gate_{slug}_{args.tag}_r{run}.jsonl"
        out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))

        s = score(rows)
        print_report(args.model, args.tag, run, s, price)
        regions = {r["served_by"] for r in rows if r["served_by"]}
        print(f"  served by: {', '.join(sorted(regions)) or 'unknown'}")
        print(f"  wall clock {time.perf_counter() - t0:.1f}s  ->  {out}")


if __name__ == "__main__":
    main()
