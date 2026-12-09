"""
src/checker.py — Stage 6: is a statement supported by the documents?

   statement -> search -> LLM judges -> SUPPORTED / CONTRADICTED / NOT_MENTIONED
                                         + the evidence (file, page, quote)
"""
import re
from typing import Literal

from pydantic import BaseModel

from src.llm import ask_llm, parse_json
from src.vectorstore import search


class Judgement(BaseModel):
    """The exact shape we force the LLM's reply to take."""
    # Field ORDER matters: the model writes them top to bottom, so it thinks
    # ("reasoning") BEFORE committing to a verdict.
    reasoning: str
    verdict: Literal["SUPPORTED", "CONTRADICTED", "NOT_MENTIONED"]
    excerpt_number: int      # which excerpt is the evidence (0 if none)
    quote: str               # words copied from that excerpt ("" if none)


SCHEMA = Judgement.model_json_schema()

SYSTEM_PROMPT = """You check whether a STATEMENT is supported by numbered EXCERPTS from company documents.

Verdicts:
- SUPPORTED: an excerpt clearly says the statement is true.
- CONTRADICTED: an excerpt clearly says something that conflicts with the statement
  (for example a different number, deadline or rule).
- NOT_MENTIONED: the excerpts do not say enough to decide. Never guess.

Rules:
1. Use ONLY the excerpts. Ignore everything you know from outside.
2. Text that only tells an author what a handbook SHOULD contain (for example
   "here you can state the dress code") is NOT evidence about the company's rules.
3. "quote" must be copied word for word from the excerpt you chose.
4. For NOT_MENTIONED use excerpt_number 0 and an empty quote.
5. CONTRADICTED requires an excerpt about the SAME topic as the statement that says
   something incompatible with it. If the excerpts are about a different topic, the
   verdict is NOT_MENTIONED, even if they seem vaguely related.

Examples (about a made-up company):
Statement: "Visitors must sign in at the front desk."
Excerpt [1]: "All visitors sign in at reception and wear a badge."
{"reasoning": "Excerpt 1 says visitors sign in at reception.", "verdict": "SUPPORTED", "excerpt_number": 1, "quote": "All visitors sign in at reception"}

Statement: "Visitors may enter without signing in."
Excerpt [1]: "All visitors sign in at reception and wear a badge."
{"reasoning": "Excerpt 1 says all visitors must sign in, which conflicts with the statement.", "verdict": "CONTRADICTED", "excerpt_number": 1, "quote": "All visitors sign in at reception"}

Statement: "The cafeteria serves breakfast."
Excerpt [1]: "Employees may park in lot B after 8 am."
{"reasoning": "None of the excerpts mention the cafeteria.", "verdict": "NOT_MENTIONED", "excerpt_number": 0, "quote": ""}

Statement: "Employees may bring their cats to the office."
Excerpt [1]: "Employees must not be impaired by alcohol or illegal drugs while on Company premises."
{"reasoning": "The statement is about cats. Excerpt 1 is about alcohol and drugs, a different topic, so nothing in the excerpts addresses pets.", "verdict": "NOT_MENTIONED", "excerpt_number": 0, "quote": ""}"""


def _normalise(text: str) -> str:
    """Lower-case and strip punctuation so quotes can be compared fairly."""
    return re.sub(r"\W+", " ", text.lower()).strip()


def check_statement(statement: str, top_k: int = 5) -> dict:
    """Judge one statement. Returns verdict, reasoning, evidence and checks."""
    hits = search(statement, top_k)

    excerpts = "\n\n".join(
        f"[{i}] (source: {h['source']}, page {h['page']})\n{h['text']}"
        for i, h in enumerate(hits, start=1)
    )
    user_prompt = f"EXCERPTS:\n{excerpts}\n\nSTATEMENT: {statement}"

    # Ask the LLM, forcing JSON in the Judgement shape.
    data = parse_json(ask_llm(SYSTEM_PROMPT, user_prompt, json_schema=SCHEMA))
    try:
        judgement = Judgement.model_validate(data)
    except Exception:
        return {"verdict": "ERROR", "reasoning": "The model's reply was not valid JSON.",
                "evidence": None, "quote": "", "quote_verified": False, "hits": hits}

    verdict = judgement.verdict
    quote_key = _normalise(judgement.quote)

    evidence = None
    if 1 <= judgement.excerpt_number <= len(hits):
        evidence = hits[judgement.excerpt_number - 1]

    # REPAIR: small models often quote the right words but name the wrong
    # excerpt number. If the quote is not inside the excerpt they pointed at,
    # look for it in ALL the excerpts and re-point the evidence to where it
    # really is. (Very short quotes are ignored: they match too easily.)
    if len(quote_key) >= 15 and not (evidence and quote_key in _normalise(evidence["text"])):
        for hit in hits:
            if quote_key in _normalise(hit["text"]):
                evidence = hit
                break

    # SAFETY RULE: no evidence, no verdict. A SUPPORTED/CONTRADICTED claim must
    # point at a real excerpt, otherwise we downgrade it.
    if verdict != "NOT_MENTIONED" and evidence is None:
        verdict = "NOT_MENTIONED"

    # DON'T TRUST, VERIFY: is the quote really inside the excerpt we show?
    quote_verified = bool(evidence and quote_key and quote_key in _normalise(evidence["text"]))

    return {
        "verdict": verdict,
        "reasoning": judgement.reasoning,
        "evidence": evidence if verdict != "NOT_MENTIONED" else None,
        "quote": judgement.quote,
        "quote_verified": quote_verified,
        "hits": hits,
    }


ICONS = {"SUPPORTED": "✅", "CONTRADICTED": "❌", "NOT_MENTIONED": "❓", "ERROR": "⚠️"}


def print_result(statement: str, result: dict) -> None:
    print(f"\nStatement: {statement}")
    print(f"  {ICONS[result['verdict']]} {result['verdict']}")
    print(f"  Why: {result['reasoning']}")
    if result["evidence"]:
        ev = result["evidence"]
        print(f"  📎 {ev['source']}, page {ev['page']}")
        check = "verified in the text" if result["quote_verified"] else "⚠️ NOT found word-for-word, check manually"
        print(f'  Quote: "{result["quote"]}"  ({check})')


# Self-test: python -m src.checker
DEMO = [
    ("Expense reports must be submitted within 30 days.", "SUPPORTED"),
    ("Original receipts are required for expenses over $100.", "CONTRADICTED"),
    ("Lost or stolen devices must be reported to IT Security within 24 hours.", "CONTRADICTED"),
    ("Employees receive 15 to 25 days of vacation depending on length of service.", "SUPPORTED"),
    ("Employees must wear business attire in the office.", "NOT_MENTIONED"),
    ("The company provides free lunch to all employees.", "NOT_MENTIONED"),
]

if __name__ == "__main__":
    correct = 0
    for statement, expected in DEMO:
        result = check_statement(statement)
        print_result(statement, result)
        match = result["verdict"] == expected
        correct += match
        print(f"  (expected {expected}: {'✓ match' if match else '✗ MISMATCH'})")
    print(f"\nScore: {correct} of {len(DEMO)} as expected")

    print("\nType your own statement (or 'quit').")
    while True:
        statement = input("\n> ").strip()
        if statement.lower() in ("quit", "exit"):
            break
        if statement:
            print_result(statement, check_statement(statement))