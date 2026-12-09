"""
src/paragraph.py — check a whole paragraph, one sentence at a time.

   paragraph -> split into sentences -> check_statement() on each -> report
"""
import csv
import io
import re
from collections import Counter

MIN_WORDS = 4          # shorter sentences ("See below.") are not claims
MAX_SENTENCES = 12     # each sentence costs ~15 s on a laptop; keep runs short

# The dot in these must not be mistaken for the end of a sentence.
ABBREVIATIONS = ["U.S.", "U.K.", "e.g.", "i.e.", "etc.", "Mr.", "Mrs.", "Ms.",
                 "Dr.", "Inc.", "Ltd.", "No.", "vs."]

ICONS = {"SUPPORTED": "✅", "CONTRADICTED": "❌", "NOT_MENTIONED": "❓",
         "ERROR": "⚠️", "SKIPPED": "➖"}


def split_sentences(text: str) -> list[str]:
    """Cut text into sentences. Handles bullet lists and abbreviations like U.S."""
    sentences = []
    for line in text.splitlines():
        line = re.sub(r"^\s*[-*•\d.)]+\s+", "", line)      # drop bullet / list markers
        line = re.sub(r"\s+", " ", line).strip()
        if not line:
            continue
        for abbr in ABBREVIATIONS:                          # hide their dots for a moment
            line = line.replace(abbr, abbr.replace(".", "<dot>"))
        # split after . ! ? when the next sentence starts with a capital or digit
        parts = re.split(r'(?<=[.!?])\s+(?=[A-Z0-9"“(])', line)
        sentences += [p.replace("<dot>", ".").strip() for p in parts if p.strip()]
    return sentences


def is_claim(sentence: str) -> bool:
    """Questions and very short fragments are not statements we can verify."""
    return not sentence.endswith("?") and len(sentence.split()) >= MIN_WORDS


def check_paragraph(text: str, progress=None, checker=None) -> list[dict]:
    """Check every sentence. progress(done, total) is called after each one."""
    if checker is None:
        from src.checker import check_statement as checker   # heavy import, so only when needed

    sentences = split_sentences(text)[:MAX_SENTENCES]
    results = []
    for i, sentence in enumerate(sentences, start=1):
        if is_claim(sentence):
            r = checker(sentence)
            results.append({
                "sentence": sentence, "verdict": r["verdict"], "reasoning": r["reasoning"],
                "evidence": r["evidence"], "quote": r["quote"],
                "quote_verified": r["quote_verified"],
            })
        else:
            results.append({"sentence": sentence, "verdict": "SKIPPED",
                            "reasoning": "Not a checkable statement (question or too short).",
                            "evidence": None, "quote": "", "quote_verified": False})
        if progress:
            progress(i, len(sentences))
    return results


def summarise(results: list[dict]) -> Counter:
    return Counter(r["verdict"] for r in results)


def to_csv(results: list[dict]) -> str:
    """The report as CSV text (opens in Excel)."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["sentence", "verdict", "source", "page", "quote", "quote_verified", "reasoning"])
    for r in results:
        ev = r["evidence"] or {}
        writer.writerow([r["sentence"], r["verdict"], ev.get("source", ""), ev.get("page", ""),
                         r["quote"], r["quote_verified"], r["reasoning"]])
    return buffer.getvalue()