"""Speech in and out.

The default needs no key: the browser's own speech recognition and speech synthesis
(Web Speech API) in mr-IN, hi-IN or en-IN, run from web/app.js. This module adds an optional
server path through Sarvam AI when SARVAM_API_KEY is set:
  speech-to-text  POST https://api.sarvam.ai/speech-to-text  (model saaras:v4 by default)
  text-to-speech  POST https://api.sarvam.ai/text-to-speech  (model bulbul:v3 by default)
The request shapes follow Sarvam's public API reference. They have not been run against
the live service from this repository's build machine, which could not reach it.
"""
from __future__ import annotations
import base64, os
import httpx

BASE = os.getenv("SARVAM_BASE_URL", "https://api.sarvam.ai").rstrip("/")
LANG_CODE = {"mr": "mr-IN", "hi": "hi-IN", "en": "en-IN"}

def enabled() -> bool:
    return bool(os.getenv("SARVAM_API_KEY"))

def _headers():
    return {"api-subscription-key": os.environ["SARVAM_API_KEY"]}

def transcribe(audio: bytes, filename: str, lang: str | None = None, client: httpx.Client | None = None) -> dict:
    """Returns {"text": ..., "lang": "mr"|"hi"|"en"|None}."""
    c = client or httpx.Client(timeout=30)
    data = {"model": os.getenv("SARVAM_STT_MODEL", "saaras:v4"),
            "language_code": LANG_CODE.get(lang or "", "unknown"), "mode": "transcribe"}
    r = c.post(f"{BASE}/speech-to-text", headers=_headers(), data=data,
               files={"file": (filename or "audio.wav", audio, "audio/wav")})
    r.raise_for_status()
    j = r.json()
    code = (j.get("language_code") or "").split("-")[0] or None
    return {"text": j.get("transcript", ""), "lang": code if code in LANG_CODE else None}

def synthesize(text: str, lang: str, client: httpx.Client | None = None) -> bytes:
    """Returns WAV bytes."""
    c = client or httpx.Client(timeout=30)
    body = {"text": text[:2400], "language_code": LANG_CODE.get(lang, "mr-IN"),
            "model": os.getenv("SARVAM_TTS_MODEL", "bulbul:v3"), "speaker": os.getenv("SARVAM_SPEAKER", "priya")}
    r = c.post(f"{BASE}/text-to-speech", headers=_headers(), json=body)
    r.raise_for_status()
    return base64.b64decode(r.json()["audios"][0])
