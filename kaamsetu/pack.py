"""The information pack: the only source of facts about rules and authorities."""
from __future__ import annotations
import json, pathlib, os
from functools import lru_cache

PACK_PATH = pathlib.Path(os.environ.get("KAAMSETU_PACK", pathlib.Path(__file__).parent / "pack" / "sources.json"))

@lru_cache(maxsize=1)
def load() -> dict:
    data = json.loads(PACK_PATH.read_text(encoding="utf-8"))
    for s in data["sources"]:
        for k in ("id", "title", "url", "quote", "en", "mr", "hi"):
            if not s.get(k):
                raise ValueError(f"pack entry {s.get('id')} is missing {k}")
    return data

def source(sid: str) -> dict:
    for s in load()["sources"]:
        if s["id"] == sid:
            return s
    raise KeyError(sid)

def ids() -> set[str]:
    return {s["id"] for s in load()["sources"]}
