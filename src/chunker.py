"""
src/chunker.py — Stage 2: split page text into small, overlapping chunks.

Input : the page records from loader.py   {"text", "source", "page"}
Output: chunk records, same metadata plus a unique id
        {"text", "source", "page", "chunk_id"}
"""
import config


def split_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """
    Split ONE long string into pieces of about `chunk_size` characters.
    - Neighbouring pieces share `overlap` characters.
    - We try to cut at the end of a sentence instead of mid-sentence.
    """
    # Safety check: a huge overlap would make us step backwards forever.
    assert overlap < chunk_size // 2, "overlap must be less than half the chunk size"

    if len(text) <= chunk_size:      # short text: one chunk is enough
        return [text]

    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))

        # Not at the end of the text yet? Then try to end the chunk neatly:
        # find the last sentence ending (". ", "? ", "! ") inside the window.
        if end < len(text):
            window = text[start:end]
            cut = max(window.rfind(". "), window.rfind("? "), window.rfind("! "))
            # Only accept the cut if the chunk stays at least half full.
            if cut > chunk_size * 0.5:
                end = start + cut + 1        # +1 keeps the full stop itself

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end >= len(text):                 # we reached the end: done
            break

        # Step back by `overlap` so the next chunk repeats a little text...
        start = end - overlap
        # ...but don't begin in the middle of a word: jump to the next space.
        next_space = text.find(" ", start)
        if next_space != -1 and next_space < end:
            start = next_space + 1

    return chunks


def chunk_pages(pages: list[dict]) -> list[dict]:
    """Turn page records into chunk records, keeping the metadata."""
    chunks = []
    for page in pages:
        pieces = split_text(page["text"], config.CHUNK_SIZE, config.CHUNK_OVERLAP)
        for i, piece in enumerate(pieces):
            chunks.append({
                "text": piece,
                "source": page["source"],
                "page": page["page"],
                # Unique label, e.g. "handbook.pdf-p3-c1" = page 3, 2nd chunk
                "chunk_id": f"{page['source']}-p{page['page']}-c{i}",
            })
    return chunks


# Quick self-test: python -m src.chunker
if __name__ == "__main__":
    from src.loader import load_all_pdfs

    pages = load_all_pdfs()
    chunks = chunk_pages(pages)

    sizes = [len(c["text"]) for c in chunks]
    print(f"\n{len(pages)} pages -> {len(chunks)} chunks")
    print(f"Chunk length: min {min(sizes)}, "
          f"average {sum(sizes) // len(sizes)}, max {max(sizes)} characters")

    # Find two neighbouring chunks from the same page and show where they meet.
    for a, b in zip(chunks, chunks[1:]):
        if a["source"] == b["source"] and a["page"] == b["page"]:
            print(f"\n--- The END of [{a['chunk_id']}] ---")
            print("..." + a["text"][-200:])
            print(f"\n--- The START of [{b['chunk_id']}] ---")
            print(b["text"][:200] + "...")
            break