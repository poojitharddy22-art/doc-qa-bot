"""
src/rag.py — Stage 5: the complete RAG pipeline for answering questions.

   question -> search (Stage 4) -> build prompt -> LLM -> answer + sources
"""
import re

from src.llm import ask_llm
from src.vectorstore import search

# Chunks scoring below this are treated as "not relevant at all".
# (A starting guess: we'll calibrate it with real questions.)
MIN_SCORE = 0.25

NOT_FOUND = "I couldn't find this in the documents."

SYSTEM_PROMPT = f"""You are a careful assistant that answers questions about company documents.

RULES:
1. Use ONLY the numbered excerpts given by the user. Never use outside knowledge.
2. If the excerpts do not clearly contain the answer, reply with exactly: "{NOT_FOUND}"
3. Be concise: one to three sentences.
4. After each fact, cite the excerpt number in square brackets, like [1] or [2].
5. Never invent numbers, dates, names or policies.
6. Some excerpts come from templates that tell authors what to write. Do not treat
   those instructions as the company's actual policy."""


def build_user_prompt(question: str, hits: list[dict]) -> str:
    """Put the retrieved chunks and the question into one message for the LLM."""
    excerpts = "\n\n".join(
        f"[{i}] (source: {hit['source']}, page {hit['page']})\n{hit['text']}"
        for i, hit in enumerate(hits, start=1)
    )
    return f"EXCERPTS:\n{excerpts}\n\nQUESTION: {question}"


def answer_question(question: str, top_k: int = 4) -> dict:
    """Return {"answer": str, "sources": [chunk, ...], "top_score": float}."""
    # 1. RETRIEVE: find the closest chunks, dropping clearly irrelevant ones.
    found = search(question, top_k)
    top_score = found[0]["score"] if found else 0.0   # best match, for tuning
    hits = [h for h in found if h["score"] >= MIN_SCORE]
    if not hits:
        return {"answer": NOT_FOUND, "sources": [], "top_score": top_score}

    # 2. GENERATE: the LLM writes an answer using only those chunks.
    answer = ask_llm(SYSTEM_PROMPT, build_user_prompt(question, hits)).strip()

    # 3. CITE: the model only writes numbers like [2]. WE map each number back
    #    to the real file and page, so a citation can never be made up.
    if "couldn't find" in answer.lower():
        return {"answer": NOT_FOUND, "sources": [], "top_score": top_score}

    cited = sorted({int(n) for n in re.findall(r"\[(\d+)\]", answer)})
    sources = [hits[n - 1] for n in cited if 1 <= n <= len(hits)]
    return {"answer": answer, "sources": sources or hits, "top_score": top_score}


# Interactive self-test: python -m src.rag
if __name__ == "__main__":
    print("Ask a question about your documents (type 'quit' to stop).")
    while True:
        question = input("\n> ").strip()
        if question.lower() in ("quit", "exit"):
            break
        if not question:
            continue
        result = answer_question(question)
        print(f"\n{result['answer']}")
        for hit in result["sources"]:
            print(f"   📎 {hit['source']}, page {hit['page']} (score {hit['score']:.2f})")
        print(f"   (best retrieval score for this question: {result['top_score']:.2f})")