"""Optional language model, used only to say a checked answer in simpler words.

Off unless LLM_API_KEY is set. Any OpenAI-compatible chat endpoint works (LLM_BASE_URL,
LLM_MODEL). The model never sees anything but the checked answer, and its rewrite is kept
only if guard.verify_text finds no new numbers, no unknown source ids and no legal
conclusions. Otherwise the checked answer is used as it is.
"""
from __future__ import annotations
import os
import httpx
from .guard import verify_text

LANG_NAME = {"mr": "Marathi", "hi": "Hindi", "en": "English"}

def enabled() -> bool:
    return bool(os.getenv("LLM_API_KEY"))

def _call(prompt: str) -> str:
    base = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    r = httpx.post(f"{base}/chat/completions", timeout=20,
                   headers={"Authorization": f"Bearer {os.environ['LLM_API_KEY']}"},
                   json={"model": os.getenv("LLM_MODEL", "gpt-4o-mini"), "temperature": 0,
                         "messages": [{"role": "user", "content": prompt}]})
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()

def simplify(text: str, lang: str, call=None) -> tuple[str, str]:
    """Returns (text, status). status is off, used, rejected or error."""
    if call is None:
        if not enabled():
            return text, "off"
        call = _call
    prompt = (f"Rewrite this for a factory worker who reads little, in simple spoken {LANG_NAME.get(lang, 'Marathi')}. "
              "Keep every number exactly. Add no new facts, numbers or advice. Do not say anything is illegal or "
              "that they will win. Reply with the rewrite only.\n\n" + text)
    try:
        out = call(prompt)
    except Exception:
        return text, "error"
    if not out or verify_text(out, text):
        return text, "rejected"
    return out, "used"
