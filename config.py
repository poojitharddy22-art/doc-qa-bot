"""
config.py — every setting for the project lives here.

Why: if you ever want to change the model or a folder path, you change it
in ONE place instead of hunting through every file.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

# Read the .env file and load its lines as environment variables.
load_dotenv()

# ---------- Paths ----------
# Path(__file__).parent = the folder this file is in (the project root).
# Building paths this way works on Windows, Mac and Linux alike.
PROJECT_ROOT = Path(__file__).parent
DOCS_DIR = PROJECT_ROOT / "data" / "docs"     # where your PDFs go
CHROMA_DIR = PROJECT_ROOT / "chroma_db"       # where the vector DB is saved

# ---------- LLM settings ----------
# os.getenv("NAME", default) -> the value from .env, or the default if missing.
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "anthropic").lower()
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")

# ---------- Embedding settings (explained fully in Build Stage 3) ----------
EMBEDDING_MODEL = "all-MiniLM-L6-v2"   # small, fast, free, runs locally

# ---------- Chunking settings (Stage 2) ----------
CHUNK_SIZE = 800       # target characters per chunk (~1-2 paragraphs)
CHUNK_OVERLAP = 150    # characters shared between neighbouring chunks