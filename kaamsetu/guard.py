"""Guardrail on everything the assistant says.

1. Before answering: requests for a legal verdict are refused, and mentions of violence,
   confinement or child labour are escalated, whatever else the message asks.
2. After drafting: every sentence must either come from a fixed template or pass
   `verify_text`, which rejects numbers not found in the slip or the pack, pack ids that do
   not exist, and wording that states legal advice as fact.
"""
from __future__ import annotations
import re
from . import pack

# Phrases that would state a legal conclusion as fact. Checked on any generated text.
ASSERTIVE = [
    r"\byou will win\b", r"\byou are entitled\b", r"\bthis is illegal\b", r"\bit is illegal\b",
    r"\bthe employer broke the law\b", r"\byour employer (?:has )?(?:broken|violated)\b", r"\bguaranteed\b",
    r"\byou must sue\b", r"\byou should sue\b", r"\blegally (?:you|he|she|they) (?:must|will)\b",
    "तुम्ही जिंकाल", "हे बेकायदेशीर आहे", "तुम्हाला हक्क आहे", "कायद्याचा भंग केला",
    "आप जीतेंगे", "यह गैरकानूनी है", "आपका हक़ बनता है", "कानून तोड़ा",
]

def states_legal_advice(text: str) -> bool:
    low = text.lower()
    return any(re.search(p, low) if p.startswith(r"\b") else p in text for p in ASSERTIVE)

NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")

def _numbers(text: str) -> set[str]:
    t = text.translate(str.maketrans("०१२३४५६७८९", "0123456789"))
    out = set()
    for m in NUM.findall(t):
        v = m.replace(",", "").rstrip(".")
        if not v:
            continue
        try:
            f = float(v)
        except ValueError:
            continue
        out.add(f"{f:.2f}")
    return out

def verify_text(text: str, allowed_text: str) -> list[str]:
    """Problems with `text`, a generated rewrite of `allowed_text`. Empty list means it passes."""
    problems = []
    extra = _numbers(text) - _numbers(allowed_text)
    if extra:
        problems.append("numbers not in the source: " + ", ".join(sorted(extra)))
    known = set(pack.ids())
    for sid in re.findall(r"\[([A-Z][A-Z0-9-]{2,})\]", text):
        if sid not in known:
            problems.append(f"unknown source id {sid}")
    if states_legal_advice(text):
        problems.append("states legal advice as fact")
    return problems
