"""
src/vectorstore.py — Stage 4: store chunk embeddings and search them.

  build_index(chunks)      -> embed every chunk and save it in ChromaDB
  search(question, top_k)  -> the top_k chunks closest in meaning to the question
"""
import chromadb
from chromadb.config import Settings

import config
from src.embedder import embed_texts

COLLECTION_NAME = "handbook_chunks"   # a "collection" = one table of vectors

_client = None   # opened once and reused


def get_client():
    """Open (or create) the on-disk database in the chroma_db folder."""
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(
            path=str(config.CHROMA_DIR),
            settings=Settings(anonymized_telemetry=False),  # no usage reporting
        )
    return _client


def get_collection():
    """Get the collection of chunks, creating it if it doesn't exist yet."""
    return get_client().get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},   # compare vectors by cosine
    )


def build_index(chunks: list[dict], batch_size: int = 100) -> int:
    """
    Embed all chunks and store them. Starts from a clean slate each time,
    so the database always matches the documents currently in data/docs.
    Returns how many chunks are stored.
    """
    client = get_client()
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass                                  # first run: nothing to delete

    collection = get_collection()

    # Work in batches so very large documents don't overload memory.
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        texts = [c["text"] for c in batch]
        collection.upsert(
            ids=[c["chunk_id"] for c in batch],           # unique labels
            embeddings=embed_texts(texts),                # the 384 numbers
            documents=texts,                              # the original text
            metadatas=[{"source": c["source"], "page": c["page"]} for c in batch],
        )
    return collection.count()


def search(question: str, top_k: int = 4) -> list[dict]:
    """Return the top_k chunks whose meaning is closest to the question."""
    collection = get_collection()
    if collection.count() == 0:
        raise RuntimeError("The index is empty. Build it first: python -m src.vectorstore")

    question_vector = embed_texts([question])         # embed the question too!
    result = collection.query(
        query_embeddings=question_vector,
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    # Chroma returns one list per question; we sent one, so take element [0].
    hits = []
    for text, meta, distance in zip(
        result["documents"][0], result["metadatas"][0], result["distances"][0]
    ):
        hits.append({
            "text": text,
            "source": meta["source"],
            "page": meta["page"],
            "score": 1 - distance,    # cosine distance -> similarity (higher = better)
        })
    return hits


def print_hits(question: str, top_k: int = 4) -> None:
    """Pretty-print the search results for one question."""
    print(f"\nQ: {question}")
    for rank, hit in enumerate(search(question, top_k), start=1):
        preview = hit["text"][:180].replace("\n", " ")
        print(f"  {rank}. score {hit['score']:.2f} | {hit['source']} | page {hit['page']}")
        print(f'     "{preview}..."')


# Self-test: python -m src.vectorstore
if __name__ == "__main__":
    from src.chunker import chunk_pages
    from src.loader import load_all_pdfs

    chunks = chunk_pages(load_all_pdfs())
    total = build_index(chunks)
    print(f"\n✅ Stored {total} chunks in {config.CHROMA_DIR}")

    for question in [
        "How many vacation days do I get?",
        "What should I do if my laptop is stolen?",
        "Can I work from home?",
    ]:
        print_hits(question)

    # Your turn: ask anything, and see what the search finds.
    print("\nType your own question (or 'quit' to stop).")
    while True:
        question = input("\n> ").strip()
        if question.lower() in ("quit", "exit"):
            break
        
        if question:
            print_hits(question)