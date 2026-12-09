"""
evaluation/run_eval.py — measure how well the Statement Checker works.

   python -m evaluation.run_eval        run every test case (takes several minutes)
   python -m evaluation.run_eval 5      run only the first 5 (quick try)

Writes evaluation/results.csv (every answer) and evaluation/results.md (a summary
you can paste into your README).
"""
import csv
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

from evaluation.cases import CASES
from src.checker import check_statement

LABELS = ["SUPPORTED", "CONTRADICTED", "NOT_MENTIONED"]
OUT_DIR = Path(__file__).parent


def _norm(text: str) -> str:
    return re.sub(r"\W+", " ", text.lower()).strip()


def contains(text: str, phrase: str) -> bool:
    return _norm(phrase) in _norm(text)


def run_case(case: dict) -> dict:
    """Run ONE test case and record everything we want to measure."""
    started = time.time()
    result = check_statement(case["statement"])
    phrase = case.get("evidence_contains")

    retrieval_hit = evidence_ok = None
    if phrase:   # only cases whose answer really exists in the documents
        # Did SEARCH bring the right passage into the top results?
        retrieval_hit = any(contains(h["text"], phrase) for h in result["hits"])
        # Did the checker CITE the right passage?
        evidence_ok = bool(result["evidence"] and contains(result["evidence"]["text"], phrase))

    return {
        "category": case["category"],
        "statement": case["statement"],
        "expected": case["expected"],
        "predicted": result["verdict"],
        "correct": result["verdict"] == case["expected"],
        "retrieval_hit": retrieval_hit,
        "evidence_ok": evidence_ok,
        "quote_verified": result["quote_verified"] if result["evidence"] else None,
        "seconds": round(time.time() - started, 1),
        "reasoning": result["reasoning"],
    }


def pct(part: int, whole: int) -> str:
    return f"{part}/{whole} = {part / whole:.0%}" if whole else "n/a"


def summarise(rows: list[dict]) -> str:
    """Turn the raw rows into a readable markdown report."""
    out = []
    n = len(rows)
    out.append("# Evaluation results\n")
    out.append(f"**Verdict accuracy: {pct(sum(r['correct'] for r in rows), n)}**\n")

    # --- accuracy per category ---
    out.append("## Accuracy by kind of statement\n")
    out.append("| Category | Correct |\n|---|---|")
    by_cat = defaultdict(list)
    for r in rows:
        by_cat[r["category"]].append(r)
    for cat, items in by_cat.items():
        out.append(f"| {cat} | {pct(sum(r['correct'] for r in items), len(items))} |")

    # --- confusion matrix ---
    out.append("\n## Confusion matrix (rows = correct answer, columns = what the bot said)\n")
    cols = LABELS + ["ERROR"]
    out.append("| expected \\ predicted | " + " | ".join(cols) + " |")
    out.append("|---|" + "---|" * len(cols))
    for exp in LABELS:
        counts = [sum(1 for r in rows if r["expected"] == exp and r["predicted"] == c) for c in cols]
        out.append(f"| **{exp}** | " + " | ".join(map(str, counts)) + " |")

    # --- the most dangerous mistake ---
    false_support = [r for r in rows if r["predicted"] == "SUPPORTED" and r["expected"] != "SUPPORTED"]
    out.append(f"\n**False 'Supported' answers (the most harmful error): {len(false_support)}**\n")

    # --- separate the R from the G ---
    with_evidence = [r for r in rows if r["retrieval_hit"] is not None]
    out.append("## Retrieval vs. judging\n")
    out.append(f"- Search found the right passage in its top results: "
               f"{pct(sum(r['retrieval_hit'] for r in with_evidence), len(with_evidence))}")
    out.append(f"- The bot cited the right passage: "
               f"{pct(sum(r['evidence_ok'] for r in with_evidence), len(with_evidence))}")
    cited = [r for r in rows if r["quote_verified"] is not None]
    out.append(f"- Quotes found word-for-word in the passage: "
               f"{pct(sum(r['quote_verified'] for r in cited), len(cited))}")
    out.append(f"- Average time per statement: {sum(r['seconds'] for r in rows) / n:.0f} seconds")

    # --- error analysis: read every failure ---
    failures = [r for r in rows if not r["correct"]]
    out.append(f"\n## Mistakes to study ({len(failures)})\n")
    for r in failures:
        out.append(f"- **{r['statement']}**  \n  expected {r['expected']}, got {r['predicted']}. "
                   f"Search found the right passage: {r['retrieval_hit']}.  \n  Model said: {r['reasoning']}")
    return "\n".join(out)


if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else len(CASES)
    cases = CASES[:limit]

    rows = []
    for i, case in enumerate(cases, start=1):
        row = run_case(case)
        rows.append(row)
        mark = "✓" if row["correct"] else "✗"
        print(f"[{i}/{len(cases)}] {mark} expected {row['expected']:<13} got {row['predicted']:<13} "
              f"({row['seconds']}s)  {case['statement'][:60]}")

    with open(OUT_DIR / "results.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    report = summarise(rows)
    (OUT_DIR / "results.md").write_text(report, encoding="utf-8")
    print("\n" + report)
    print(f"\nSaved: {OUT_DIR / 'results.csv'} and {OUT_DIR / 'results.md'}")
