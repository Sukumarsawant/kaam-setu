"""Reads a wage slip (PDF, image or text) into named fields.

Only values printed on the slip are extracted; nothing is guessed. Each field keeps the
line it was read from, so every later statement can point back to the slip."""
from __future__ import annotations
import io, re
from dataclasses import dataclass, field, asdict

# Labels seen on Indian wage slips, in English, Marathi and Hindi. Order matters: longer first.
LABELS: dict[str, list[str]] = {
    "employer": ["employer", "company name", "company", "establishment", "कंपनी", "आस्थापना", "मालक", "नियोक्ता"],
    "employee": ["employee name", "name of employee", "employee", "name", "कामगाराचे नाव", "कर्मचारी का नाम", "नाव", "नाम"],
    "uan": ["uan no", "uan number", "uan"],
    "pf_number": ["pf no", "pf number", "pf a/c no", "pf account"],
    "esi_number": ["esi no", "esic no", "ip number", "esi number"],
    "month": ["pay period", "salary for the month of", "wage period", "month", "for the month", "पगार महिना", "महिना", "वेतन माह", "माह"],
    "pay_date": ["date of payment", "payment date", "paid on", "pay date", "पगार दिल्याची तारीख", "भुगतान तिथि"],
    "days_paid": ["paid days", "days paid", "days worked", "payable days", "हजर दिवस", "कामाचे दिवस", "कार्य दिवस"],
    "basic": ["basic salary", "basic pay", "basic wages", "basic", "मूळ वेतन", "मूल वेतन"],
    "da": ["dearness allowance", "d.a.", "da", "महागाई भत्ता", "महंगाई भत्ता"],
    "hra": ["house rent allowance", "h.r.a.", "hra", "घरभाडे भत्ता", "मकान किराया भत्ता"],
    "overtime": ["overtime", "o.t.", "ot", "अतिकालिक", "ओव्हरटाइम", "ओवरटाइम"],
    "other_allowance": ["special allowance", "other allowance", "conveyance", "allowance", "इतर भत्ता", "अन्य भत्ता"],
    "gross": ["gross earnings", "gross salary", "gross wages", "total earnings", "gross", "एकूण कमाई", "सकल वेतन", "कुल आय"],
    "epf": ["provident fund", "employee pf", "pf contribution", "epf", "pf", "भविष्य निर्वाह निधी", "भविष्य निधि"],
    "esi": ["esi contribution", "esic", "esi", "ई.एस.आय", "ई.एस.आई"],
    "pt": ["professional tax", "prof. tax", "p.tax", "pt", "व्यवसाय कर", "व्यावसायिक कर"],
    "tds": ["income tax", "tds", "आयकर"],
    "advance": ["salary advance", "advance", "loan", "उचल", "अग्रिम"],
    "fine": ["fine", "penalty", "दंड", "जुर्माना"],
    "other_deduction": ["other deduction", "other deductions", "canteen", "uniform", "इतर कपात", "अन्य कटौती"],
    "total_deductions": ["total deductions", "total deduction", "deductions total", "एकूण कपात", "कुल कटौती"],
    "net": ["net pay", "net salary", "net amount", "take home", "net wages", "net payable", "निव्वळ पगार", "हातात पगार", "शुद्ध वेतन"],
}
EARNINGS = ["basic", "da", "hra", "overtime", "other_allowance"]
DEDUCTIONS = ["epf", "esi", "pt", "tds", "advance", "fine", "other_deduction"]
MONEY = set(EARNINGS + DEDUCTIONS + ["gross", "total_deductions", "net"])
TEXT = ["employer", "employee", "uan", "pf_number", "esi_number", "month", "pay_date"]

DEV = str.maketrans("०१२३४५६७८९", "0123456789")
NUM = re.compile(r"(?<![\w/.-])(?:rs\.?|₹|inr)?\s*(\d{1,3}(?:,\d{2,3})+|\d+)(?:\.(\d{1,2}))?(?![\w/])", re.I)

@dataclass
class Field:
    name: str
    value: float | str
    line: str

@dataclass
class Payslip:
    fields: dict[str, Field] = field(default_factory=dict)
    text: str = ""
    source: str = "text"

    def get(self, k):
        f = self.fields.get(k)
        return None if f is None else f.value

    def to_dict(self):
        return {"source": self.source, "fields": {k: asdict(v) for k, v in self.fields.items()}}

def _norm(s: str) -> str:
    return s.translate(DEV)

THOUSANDS_DOT = re.compile(r"(?<!\d)(\d{1,3})[.,]{1,2}(\d{3})(?!\d)")

def _money(s: str) -> float | None:
    # OCR often reads the thousands comma as a dot ("9.650") or as both ("7.,750"). Slips print
    # rupees with at most two decimals, so a dot followed by exactly three digits is a separator.
    s = THOUSANDS_DOT.sub(lambda m: m.group(1) + "," + m.group(2), s)
    m = NUM.search(s)
    if not m:
        return None
    whole = m.group(1).replace(",", "")
    return float(whole + ("." + m.group(2) if m.group(2) else ""))

def _label_hits(line: str):
    low = line.lower()
    hits = []
    for name, labels in LABELS.items():
        for lab in labels:
            # OCR drops spaces ("EmployeeName"), so a space in a label may be missing
            pat = r"(?<![\wऀ-ॿ])" + re.escape(lab).replace(r"\ ", r"\s*") + r"(?![\wऀ-ॿ])"
            for m in re.finditer(pat, low):
                hits.append((m.start(), m.end(), name, len(lab)))
    # Keep the longest label at each position, and drop labels inside longer ones.
    hits.sort(key=lambda h: (h[0], -h[3]))
    out, last_end = [], -1
    for h in hits:
        if h[0] >= last_end:
            out.append(h); last_end = h[1]
    return out

def parse_text(text: str, source: str = "text") -> Payslip:
    slip = Payslip(text=text, source=source)
    for raw in text.splitlines():
        line = _norm(raw).strip()
        if not line:
            continue
        hits = _label_hits(line)
        for i, (start, end, name, _) in enumerate(hits):
            if name in slip.fields:
                continue
            seg_end = hits[i + 1][0] if i + 1 < len(hits) else len(line)
            seg = line[end:seg_end].strip(" :-=|\t")
            if name in MONEY:
                v = _money(seg)
                if v is not None:
                    slip.fields[name] = Field(name, v, raw.strip())
            elif seg:
                val = seg
                if name == "uan":
                    m = re.search(r"\d{12}", seg.replace(" ", ""))
                    if not m:
                        continue
                    val = m.group(0)
                elif name in ("pay_date",):
                    m = re.search(r"\d{1,2}[-/.]\d{1,2}[-/.]\d{2,4}|\d{4}-\d{2}-\d{2}", seg)
                    if not m:
                        continue
                    val = m.group(0)
                slip.fields[name] = Field(name, val, raw.strip())
    if "employer" not in slip.fields:
        # Many slips print the firm's name, unlabelled, as the first line.
        for raw in text.splitlines():
            line = raw.strip()
            if not line:
                continue
            if re.search(r"[A-Za-zऀ-ॿ]{3}", line) and not re.search(r"\d", line) and not _label_hits(_norm(line)) \
                    and not re.search(r"(?i)salary|pay\s*slip|wage|पगार|वेतन", line):
                slip.fields["employer"] = Field("employer", line, line)
            break
    if "days_paid" in slip.fields:
        v = _money(str(slip.fields["days_paid"].value))
        if v is not None:
            slip.fields["days_paid"].value = v
    return slip

def read_pdf(data: bytes) -> str:
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(data))
    return "\n".join((p.extract_text() or "") for p in reader.pages)

_ocr = None
def ocr_fix(line: str) -> str:
    """Undo common OCR slips on printed English text: glued label and number ("Basic10,900"),
    and a capital I read as 1 in "ESI" ("ES188" for "ESI 88")."""
    line = re.sub(r"\bES1(?=\d)", "ESI ", line)
    line = re.sub(r"(?<![\d,.])0(?=[a-z]{3})", "O", line)            # "0vertime", "0ctober"
    line = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", line)                   # "RahulPawarUAN"
    line = re.sub(r"(?<=[A-Za-z])(?=\d)", " ", line)
    line = re.sub(r"(?<=\d)(?=[A-Za-z]{2})", " ", line)
    return line

def read_image(data: bytes) -> str:
    """OCR with RapidOCR (runs offline, English and digits). Joins boxes into lines by height."""
    global _ocr
    import numpy as np, cv2
    from rapidocr_onnxruntime import RapidOCR
    if _ocr is None:
        _ocr = RapidOCR()
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("not an image")
    result, _ = _ocr(img)
    boxes = sorted(((b[0][0][1], b[0][0][0], b[1]) for b in (result or [])))
    lines, cur, cur_y = [], [], None
    for y, x, t in boxes:
        if cur_y is not None and abs(y - cur_y) > 12:
            lines.append(" ".join(w for _, w in sorted(cur))); cur = []
        cur.append((x, t)); cur_y = y if cur_y is None or not cur[:-1] else cur_y
        if len(cur) == 1:
            cur_y = y
    if cur:
        lines.append(" ".join(w for _, w in sorted(cur)))
    return "\n".join(lines)

def read(data: bytes, filename: str) -> Payslip:
    name = filename.lower()
    if name.endswith(".pdf") or data[:4] == b"%PDF":
        return parse_text(read_pdf(data), "pdf")
    if name.endswith((".png", ".jpg", ".jpeg", ".webp")):
        return parse_text("\n".join(ocr_fix(l) for l in read_image(data).splitlines()), "image")
    return parse_text(data.decode("utf-8", errors="replace"), "text")
