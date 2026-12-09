"""
src/llm.py — one function that talks to whichever LLM is set in .env.

The rest of the project calls ask_llm() and never needs to know whether the
answer came from Ollama (free, local) or Claude (API).
"""
import json
import re

import config


def ask_llm(system_prompt: str, user_prompt: str, json_schema: dict | None = None) -> str:
    """
    Send instructions + a question to the LLM and return its text reply.
    If json_schema is given, the reply is a JSON object in that shape.
    """
    if config.LLM_PROVIDER == "ollama":
        import ollama

        response = ollama.chat(
            model=config.OLLAMA_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},  # the rules
                {"role": "user", "content": user_prompt},      # excerpts + question
            ],
            format=json_schema,           # Ollama forces the reply to match the schema
            options={"temperature": 0},   # 0 = most predictable, best for facts
        )
        return response["message"]["content"]

    if config.LLM_PROVIDER == "anthropic":
        import anthropic

        if json_schema:
            system_prompt += ("\n\nReply with ONLY a JSON object matching this schema, "
                              "and no other text:\n" + json.dumps(json_schema))
        client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
        response = client.messages.create(
            model=config.ANTHROPIC_MODEL,
            max_tokens=1024,              # maximum length of the reply
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        return response.content[0].text

    raise ValueError(f"Unknown LLM_PROVIDER '{config.LLM_PROVIDER}' (use 'ollama' or 'anthropic')")


def parse_json(text: str) -> dict | None:
    """Pull a JSON object out of the model's reply. Returns None if it can't."""
    match = re.search(r"\{.*\}", text, re.DOTALL)   # from the first { to the last }
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None