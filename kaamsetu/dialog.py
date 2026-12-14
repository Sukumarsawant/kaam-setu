"""One conversation with a worker: keeps what was said, asks only for missing facts,
and answers from the slip and the information pack.

Every response carries `sources`: the pack ids and slip fields its sentences rest on.
"""
from __future__ import annotations
import datetime as dt, re, time
from dataclasses import dataclass, field
from . import checks, casefile, intents, llm, payslip
from .texts import t, finding_text, field_name, LANGS

PATHWAY_INTENTS = {"late_wages", "short_wages", "final_settlement", "pf_issue"}
MONTH_NAMES = {"en": ["January", "February", "March", "April", "May", "June", "July", "August", "September",
                      "October", "November", "December"]}

@dataclass
class Session:
    lang: str = "mr"
    slip: payslip.Payslip | None = None
    findings: list = field(default_factory=list)
    pathway: str | None = None
    known: dict = field(default_factory=dict)
    docs: dict = field(default_factory=dict)
    pending: str | None = None
    log: list = field(default_factory=list)
    today: dt.date = field(default_factory=dt.date.today)

def _resp(s: Session, text: str, intent: str, sources=(), ask=None, cf=None, simplify=False) -> dict:
    status = "off"
    if simplify:
        text, status = llm.simplify(text, s.lang)
    r = {"text": text, "lang": s.lang, "intent": intent, "sources": list(dict.fromkeys(sources)),
         "ask": ask, "casefile": cf.to_dict() if cf else None, "llm": status}
    s.log.append({"t": round(time.time(), 3), "intent": intent, "ask": ask, "sources": r["sources"]})
    return r

def _month_label(s: Session, rel: int) -> str:
    y, m = s.today.year, s.today.month + rel
    while m < 1:
        y, m = y - 1, m + 12
    return f"{MONTH_NAMES['en'][m - 1]} {y}"

def _fill_from_text(s: Session, text: str, sl: dict) -> None:
    if "month" in sl and not s.known.get("month"):
        s.known["month"] = sl["month"] + (f" {s.today.year}" if not re.search(r"20\d\d", text) else "")
    elif "month_rel" in sl and not s.known.get("month"):
        s.known["month"] = _month_label(s, sl["month_rel"])
    if "amount" in sl:
        s.known.setdefault("amount", sl["amount"])

def _answer_pending(s: Session, text: str) -> bool:
    k, raw = s.pending, text.strip()
    if not k or not raw:
        return False
    sl = intents.slots(text)
    if k != "month" and not s.known.get("month") and ("month" in sl or "month_rel" in sl):
        # they answered with the month although we asked something else: keep it, ask again
        _fill_from_text(s, text, sl)
        return True
    if k == "month":
        if "month" in sl or "month_rel" in sl:
            _fill_from_text(s, text, sl)
        else:
            s.known["month"] = raw
    elif k == "uan":
        digits = re.sub(r"\D", "", raw.translate(str.maketrans("०१२३४५६७८९", "0123456789")))
        if len(digits) != 12:
            return False
        s.known["uan"] = digits
        s.docs["uan"] = True
    else:
        s.known[k] = raw[:120]
    s.pending = None
    return True

ASK_KEY = {"month": "ask_month", "employer": "ask_employer", "left_date": "ask_left_job", "uan": None}
ASK_UAN = {"en": "What is your 12-digit UAN? It is on your wage slip or PF passbook.",
           "mr": "तुमचा 12 अंकी यूएएन काय आहे? तो पगार स्लिपवर किंवा पीएफ पासबुकवर असतो.",
           "hi": "आपका 12 अंकों का यूएएन क्या है? यह वेतन पर्ची या पीएफ पासबुक पर होता है।"}

def _next_step(s: Session, intent: str) -> dict:
    p = casefile.PATHWAYS[s.pathway]
    for k in p["facts"]:
        if not s.known.get(k):
            s.pending = k
            q = ASK_UAN[s.lang] if k == "uan" else t(ASK_KEY[k], s.lang)
            return _resp(s, q, intent, ask=k)
    cf = casefile.build(s.pathway, s.lang, s.known, s.docs, s.findings)
    lines = [t("casefile_ready", s.lang)] + [f["text"] for f in cf.findings] + [cf.next_action]
    src = [x["id"] for x in cf.sources] + [c for f in cf.findings for c in f["cites"]]
    return _resp(s, "\n".join(lines), intent, sources=src, cf=cf)

def read_slip(s: Session, data: bytes, filename: str) -> dict:
    slip = payslip.read(data, filename)
    money = [k for k, f in slip.fields.items() if isinstance(f.value, (int, float))]
    if len(money) < 2:
        return _resp(s, t("slip_unreadable", s.lang), "slip_unreadable")
    s.slip, s.findings = slip, checks.run(slip)
    s.docs["wage_slip"] = True
    for k in ("employer", "month", "uan"):
        if slip.get(k) and not s.known.get(k):
            s.known[k] = str(slip.get(k))
    if slip.get("uan"):
        s.docs["uan"] = True
    return explain(s, "slip_read")

def explain(s: Session, intent: str = "explain_slip") -> dict:
    if s.slip is None:
        return _resp(s, t("need_slip", s.lang), intent, ask="slip")
    lines = [t("slip_read", s.lang, n=len(s.slip.fields))]
    for k in ("gross", "total_deductions", "net"):
        v = s.slip.get(k)
        if isinstance(v, (int, float)):
            lines.append(f"{field_name(k, s.lang)}: {checks._rs(v)}")
    asks = [f for f in s.findings if f.kind in ("ask", "missing")]
    lines += [finding_text(f, s.lang) for f in asks] or [t("nothing_wrong", s.lang)]
    src = [f"slip:{k}" for k in ("gross", "total_deductions", "net") if s.slip.get(k) is not None]
    src += [c for f in asks for c in f.cites]
    return _resp(s, "\n".join(lines), intent, sources=src, simplify=True)

def say(s: Session, text: str) -> dict:
    p = intents.parse(text, s.lang)
    strong = p.intent in ("urgent", "legal_advice", "out_of_scope") or (p.intent in PATHWAY_INTENTS and p.intent != s.pathway)
    if s.pending and not strong:
        if _answer_pending(s, text):
            # an answer such as a company name says nothing about the language they speak
            return _next_step(s, "answer")
        if p.intent == "unknown" and s.pathway:
            return _next_step(s, "reask")
    if p.lang in LANGS and (p.lang != "en" or len(text.split()) >= 3 or s.lang == "en"):
        s.lang = p.lang
    if p.intent == "urgent":
        return _resp(s, t("escalate_urgent", s.lang), "urgent")
    if p.intent == "legal_advice":
        auth = casefile.PATHWAYS[s.pathway]["authority"][s.lang] if s.pathway else casefile.AUTHORITY_WAGES[s.lang]
        src = ["EPFIGMS"] if s.pathway == "pf_issue" else ["COW-45"]
        return _resp(s, t("refuse_legal", s.lang) + "\n" + auth, "legal_advice", sources=src)
    if p.intent == "out_of_scope":
        return _resp(s, t("out_of_scope", s.lang), "out_of_scope")
    if p.intent in PATHWAY_INTENTS:
        s.pathway, s.pending = p.intent, None
        _fill_from_text(s, text, p.slots)
        return _next_step(s, p.intent)
    if p.intent == "explain_slip":
        return explain(s)
    if s.pathway and ({"month", "month_rel", "amount"} & set(p.slots)):
        # a bare month or amount while a case is open: the worker's own word replaces what the slip said
        if "month" in p.slots or "month_rel" in p.slots:
            s.known.pop("month", None)
        if "amount" in p.slots:
            s.known.pop("amount", None)
        _fill_from_text(s, text, p.slots)
        return _next_step(s, "answer")
    return _resp(s, t("not_understood", s.lang), "unknown")

def set_docs(s: Session, have: dict) -> dict | None:
    s.docs.update({k: bool(v) for k, v in have.items() if k in casefile.DOCS})
    if s.pathway:
        return _next_step(s, "docs")
    return None
