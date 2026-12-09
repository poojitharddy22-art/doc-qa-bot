"""
check_setup.py — run this to confirm your environment is ready.
Usage:  python check_setup.py
"""
import importlib
import sys

import config

print(f"Python version: {sys.version.split()[0]}")

# ---- 1. Can we import every library? ----
# (module name used in code, friendly name for the message)
libraries = [
    ("pypdf", "pypdf"),
    ("sentence_transformers", "sentence-transformers"),
    ("chromadb", "chromadb"),
    ("streamlit", "streamlit"),
    ("dotenv", "python-dotenv"),
    ("anthropic", "anthropic"),
    ("ollama", "ollama"),
]
all_ok = True
for module_name, pip_name in libraries:
    try:
        importlib.import_module(module_name)
        print(f"  ✅ {pip_name}")
    except ImportError:
        print(f"  ❌ {pip_name} is missing -> run: pip install {pip_name}")
        all_ok = False

# ---- 2. Does the docs folder exist? ----
if config.DOCS_DIR.exists():
    print(f"  ✅ Docs folder found: {config.DOCS_DIR}")
else:
    print(f"  ❌ Docs folder missing: {config.DOCS_DIR}")
    all_ok = False

# ---- 3. Can we reach the LLM? (one tiny test message) ----
print(f"\nTesting LLM provider: {config.LLM_PROVIDER}")
try:
    if config.LLM_PROVIDER == "anthropic":
        if not config.ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY is not set in your .env file")
        # Show only the first few characters: NEVER print a full key.
        print(f"  Key loaded: {config.ANTHROPIC_API_KEY[:10]}...")

        import anthropic
        client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
        response = client.messages.create(
            model=config.ANTHROPIC_MODEL,
            max_tokens=20,  # keep the answer tiny = costs a tiny fraction of a cent
            messages=[{"role": "user", "content": "Reply with exactly: Setup works!"}],
        )
        print(f"  ✅ Claude replied: {response.content[0].text}")

    elif config.LLM_PROVIDER == "ollama":
        import ollama
        response = ollama.chat(
            model=config.OLLAMA_MODEL,
            messages=[{"role": "user", "content": "Reply with exactly: Setup works!"}],
        )
        print(f"  ✅ Ollama replied: {response['message']['content']}")

    else:
        raise ValueError(f"Unknown LLM_PROVIDER '{config.LLM_PROVIDER}'")

except Exception as error:
    print(f"  ❌ LLM test failed: {error}")
    all_ok = False

print("\n🎉 All good — ready for Build Stage 1!" if all_ok else "\n⚠️  Fix the ❌ items above.")