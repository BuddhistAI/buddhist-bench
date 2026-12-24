#!/usr/bin/env python3
"""The small cost check of the Fill the gaps experiment: 5 questions, 5 AIs, web search on and off, 2 times.

python3 scripts/cost_check.py --out <folder> [--dry-run]

Asks the questions (scripts/openrouter_run.py), marks the answers (scripts/judge.py), and writes
<folder>/summary.json and SUMMARY.md: the real cost of one answer for each AI, and what the full
experiment would cost at that price. The questions are the open format examples of this repo, so the
marks say nothing about how good an AI is. Needs OPENROUTER_API_KEY. Stops at the limits below.
"""
import argparse
import json
import os
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from openrouter_run import API, OpenRouter, http_json, load_jsonl  # noqa: E402

ITEMS = ["example-exam-example-en-0002", "example-core-en-0004", "example-core-en-0005",
         "example-core-en-0006", "example-37-practices-en-0002"]
MODELS = ["openai/gpt-6.2-sol", "anthropic/claude-sonnet-5.5", "google/gemini-4-hydrogen",
          "x-ai/grok-4.7", "deepseek/deepseek-v4.1-flash"]
JUDGE = "anthropic/claude-sonnet-5.5"
REPEATS = 2
ASK_LIMIT, JUDGE_LIMIT = 7.0, 1.5  # USD; the rest of the $10 covers calls already running at the limit
# Answers in the full plan: (web search on, web search off or text given)
PLAN = {"Step 1: find the gaps": (1000, 1000),
        "Steps 2 and 3: first measurement, and the test with the text": (800, 1200),
        "Step 4: three measurements": (2400, 800)}


def key_usage(client):
    """USD spent on this key so far, as OpenRouter reports it, or None."""
    try:
        return float(http_json(f"{API}/key", headers=client.h)["data"]["usage"])
    except Exception as e:
        print(f"could not read the key's usage: {e}", file=sys.stderr)
        return None


def run(cmd):
    print("+", " ".join(cmd), file=sys.stderr)
    subprocess.run([sys.executable, *cmd], cwd=ROOT, check=True)


def mean(xs):
    return sum(xs) / len(xs) if xs else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        sys.exit(f"{out} is not empty")  # never mix two checks, never pay twice by accident
    found = {i["id"]: i for p in sorted((ROOT / "tracks").glob("*/data/en/example.jsonl")) for i in load_jsonl(p)}
    (out / "items.jsonl").write_text("".join(json.dumps(found[i], ensure_ascii=False) + "\n" for i in ITEMS),
                                     encoding="utf-8")
    before = client = None
    if not a.dry_run:
        key = os.environ.get("OPENROUTER_API_KEY")
        if not key:
            sys.exit("OPENROUTER_API_KEY is not set")
        client = OpenRouter(key)
        known = {m["id"] for m in client.models()}
        missing = [m for m in MODELS + [JUDGE] if m not in known]
        if missing:
            sys.exit(f"not on OpenRouter, nothing was spent: {', '.join(missing)}")
        before = key_usage(client)
    dry = ["--dry-run"] if a.dry_run else []
    items = str(out / "items.jsonl")
    run(["scripts/openrouter_run.py", "--items", items, "--include-examples", "--models", *MODELS,
         "--modes", "closed-book", "native-search", "--repeats", str(REPEATS), "--max-tokens", "8000",
         "--max-cost", str(ASK_LIMIT), "--out", str(out / "runs"), *dry])
    paths = sorted((out / "runs").glob("*/calls.jsonl"))
    if not paths:
        sys.exit("no answers")
    run(["scripts/judge.py", "--calls", *map(str, paths), "--items", items, "--judge", JUDGE,
         "--max-cost", str(JUDGE_LIMIT), "--out", str(out), *dry])

    calls = [c for p in paths for c in load_jsonl(p)]
    marks = load_jsonl(out / "marks.jsonl")
    groups = defaultdict(list)
    for c in calls:
        groups[(c["model"], c["mode"])].append(c)
    rows = []
    for m in MODELS:
        for mode in ("native-search", "closed-book"):
            cs = groups.get((m, mode), [])
            ok = [c for c in cs if not c.get("error")]
            use = lambda k: mean([float(c["usage"].get(k) or 0) for c in ok])  # noqa: E731
            rows.append({"model": m, "mode": mode, "answers": len(ok), "errors": len(cs) - len(ok),
                         "empty": sum(1 for c in ok if not (c.get("raw") or "").strip()),
                         "tokens_read": use("prompt_tokens"), "tokens_written": use("completion_tokens"),
                         "searches": mean([c["search"].get("requests") or 0 for c in ok]), "usd": use("cost")})
    planned = len(ITEMS) * len(MODELS) * 2 * REPEATS
    done = sum(r["answers"] for r in rows)
    judged = [float(m["usage"]["cost"]) for m in marks if m["usage"].get("cost") is not None]
    judge_usd = mean(judged)
    per = {}
    for mode in ("native-search", "closed-book"):
        v = [r["usd"] for r in rows if r["mode"] == mode]
        per[mode] = mean(v) if all(x is not None for x in v) else None  # no average when an AI is missing
    full = None
    if None not in (*per.values(), judge_usd):
        full = {k: round(s * per["native-search"] + c * per["closed-book"] + (s + c) * judge_usd, 2)
                for k, (s, c) in PLAN.items()}
    reported = sum(float(c.get("usage", {}).get("cost") or 0) for c in calls) + sum(judged)
    after = key_usage(client) if client else None
    summary = {"dry_run": a.dry_run, "planned_answers": planned, "answers": done,
               "marks_failed": sum(1 for m in marks if m["error"]), "spent_usd_reported": round(reported, 4),
               "spent_usd_key": round(after - before, 4) if None not in (before, after) else None,
               "usd_per_answer": per, "usd_per_mark": judge_usd, "full_plan_usd": full,
               "full_plan_total_usd": round(sum(full.values()), 2) if full else None, "rows": rows}
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    n = lambda x, d=0: "–" if x is None else f"{x:,.{d}f}"  # noqa: E731
    md = ["# Cost check" + (" (dry run, fake numbers)" if a.dry_run else ""), "",
          f"{done} of {planned} answers. Spent: ${n(reported, 2)} (sum of the calls), "
          f"${n(summary['spent_usd_key'], 2)} (OpenRouter's count for the key; it can be late).", "",
          "| AI | Web search | Answers | Errors | Empty | Tokens read | Tokens written | Searches | $ per answer |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    md += [f"| {r['model']} | {'on' if r['mode'] == 'native-search' else 'off'} | {r['answers']} | {r['errors']} | "
           f"{r['empty']} | {n(r['tokens_read'])} | {n(r['tokens_written'])} | {n(r['searches'], 1)} | "
           f"{n(r['usd'], 4)} |" for r in rows]
    md += ["", f"One mark by the judge: ${n(judge_usd, 4)}. Marks that failed: {summary['marks_failed']}.", "",
           "| Full plan at these prices | $ |", "| --- | --- |"]
    md += [f"| {k} | {n(v)} |" for k, v in full.items()] + [f"| **Total** | **{n(summary['full_plan_total_usd'])}** |"] \
        if full else ["| Not calculated: answers of at least one AI are missing | – |"]
    (out / "SUMMARY.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
