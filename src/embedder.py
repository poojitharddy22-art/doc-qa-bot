"""
src/embedder.py — Stage 3: turn text into embeddings (lists of 384 numbers).
"""
import os

# Windows Application Control blocks the optional "kernels" speed-up helper,
# and it only helps on GPUs anyway. This switch tells transformers not to use it.
# It must be set BEFORE the model is loaded.
os.environ["USE_HUB_KERNELS"] = "NO"

from sentence_transformers import SentenceTransformer  # noqa: E402

import config  # noqa: E402
_model = None   # the model is loaded once and reused (loading is slow)


def get_model() -> SentenceTransformer:
    """Load the embedding model the first time it's needed, then reuse it."""
    global _model
    if _model is None:
        print(f"Loading embedding model '{config.EMBEDDING_MODEL}' "
              f"(the first run downloads ~90 MB)...")
        _model = SentenceTransformer(config.EMBEDDING_MODEL)
    return _model


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Turn a list of strings into a list of embeddings (one per string)."""
    model = get_model()
    vectors = model.encode(
        texts,
        batch_size=32,                      # process 32 texts at a time
        show_progress_bar=len(texts) > 50,  # only show a bar for big jobs
        normalize_embeddings=True,          # make every vector length 1
    )
    return vectors.tolist()                 # numpy array -> plain Python lists


def similarity(vec_a: list[float], vec_b: list[float]) -> float:
    """
    How similar are two embeddings? ~1.0 = same meaning, ~0 = unrelated.
    Because our vectors have length 1, the dot product IS the cosine similarity.
    """
    return sum(a * b for a, b in zip(vec_a, vec_b))


# Quick self-test: python -m src.embedder
if __name__ == "__main__":
    import time

    # ---------- Demo 1: meaning beats matching words ----------
    query = "How many vacation days do I get?"
    candidates = [
        "Paid time off accrues with length of service, typically 15 to 25 days per year.",
        "Lost or stolen laptops must be reported to IT Security within four hours.",
        "The cafeteria is open for lunch from noon to 2 pm.",
    ]
    vectors = embed_texts([query] + candidates)
    query_vec, candidate_vecs = vectors[0], vectors[1:]

    print(f"\nQuestion: {query}")
    print(f"Each embedding has {len(query_vec)} numbers. First five: "
          f"{[round(x, 3) for x in query_vec[:5]]}\n")
    print("Similarity scores (higher = closer in meaning):")
    for text, vec in zip(candidates, candidate_vecs):
        print(f"  {similarity(query_vec, vec):.2f}  {text}")

    # ---------- Demo 2: embed all our real chunks ----------
    from src.chunker import chunk_pages
    from src.loader import load_all_pdfs

    chunks = chunk_pages(load_all_pdfs())
    started = time.time()
    chunk_vectors = embed_texts([c["text"] for c in chunks])
    seconds = time.time() - started
    print(f"\nEmbedded {len(chunk_vectors)} chunks in {seconds:.1f} seconds "
          f"({len(chunk_vectors[0])} numbers each)")