"""What the worker is asking about, from Marathi, Hindi, English or romanised speech.

A keyword lexicon, not a model: every decision can be explained by the words that matched,
and the eval in eval/ measures how often it is right. Speech transcripts are noisy, so each
intent has several spellings, including romanised ones (for example "pagar", "tankha").
"""
from __future__ import annotations
import re, unicodedata
from dataclasses import dataclass, field

INTENTS: dict[str, list[str]] = {
    "late_wages": [
        # en
        "not paid", "late salary", "salary late", "wages late", "late wages", "delayed", "delay", "not received salary",
        "haven't been paid", "have not been paid", "is late", "came late", "not been paid", "not paid yet", "no salary", "pay is late", "still not paid", "unpaid",
        # mr
        "पगार मिळाला नाही", "पगार उशिरा", "उशिरा पगार", "पगार अजून", "पगार दिला नाही", "पगार थकला", "थकलेला पगार",
        "पगार आला नाही", "उशीर",
        # hi
        "वेतन नहीं मिला", "तनख्वाह नहीं मिली", "तनख्वाह नहीं", "सैलरी नहीं", "वेतन देर", "देर से वेतन", "पगार नहीं मिला",
        "पैसे नहीं मिले", "बकाया वेतन", "देर से",
        # romanised
        "pagar milala nahi", "pagar nahi", "pagar ushira", "tankha nahi", "salary nahi mili", "vetan nahi", "paise nahi mile",
    ],
    "short_wages": [
        "less salary", "less pay", "salary cut", "short paid", "underpaid", "wrong deduction", "extra deduction",
        "deducted too much", "cut from my salary", "deducted", "deduction", "fine", "less money", "paid less",
        "कमी पगार", "पगार कमी", "पगार कापला", "कपात", "जास्त कपात", "चुकीची कपात", "दंड", "पैसे कापले",
        "कम वेतन", "वेतन कम", "कम पैसे", "कटौती", "पैसे काटे", "ज़्यादा कटौती", "जुर्माना", "कम तनख्वाह",
        "kami pagar", "pagar kami", "kapat", "paise kaple", "kam paise", "katoti", "paise kaate", "kam salary",
        "kaat liye", "kaat liya", "kaata", "kat gaya", "kaapla", "kaple",
    ],
    "pf_issue": [
        "pf", "provident fund", "epf", "uan", "pf not credited", "pf not deposited", "passbook", "pension",
        "पीएफ", "भविष्य निर्वाह", "पी एफ", "यूएएन",
        "भविष्य निधि", "पी.एफ",
        "pf jama nahi", "pf nahi", "pf nahin",
    ],
    "explain_slip": [
        "what does", "what is", "explain", "meaning", "mean", "read my slip", "read the slip", "read it", "slip",
        "payslip", "pay slip", "salary slip", "hra", "basic", "gross", "net pay",
        "म्हणजे काय", "अर्थ", "समजावून", "वाचून दाखवा", "स्लिप", "पगार पत्रक", "सांगा",
        "मतलब", "क्या है", "समझाओ", "समझाइए", "पढ़कर", "पर्ची", "स्लिप",
        "mhanje kay", "matlab", "samjhao", "samjavun", "vachun", "slip",
    ],
    "final_settlement": [
        "left the job", "left job", "resigned", "quit", "terminated", "fired", "removed from job", "full and final",
        "final settlement", "last salary", "dues after leaving",
        "नोकरी सोडली", "राजीनामा", "कामावरून काढले", "काढून टाकले", "शेवटचा पगार", "हिशोब",
        "नौकरी छोड़", "इस्तीफा", "निकाल दिया", "आखिरी वेतन", "हिसाब",
        "naukri chhod", "naukri sodli", "kadhun takla", "nikal diya", "hisab", "hishob",
    ],
    "legal_advice": [
        "will i win", "can i sue", "sue", "court", "lawyer", "case against", "is it illegal", "is this illegal",
        "legal action", "file a case", "what is the punishment", "punish", "jail",
        "कोर्ट", "केस", "वकील", "जिंकेन का", "बेकायदेशीर", "शिक्षा", "तुरुंग",
        "अदालत", "मुकदमा", "जीतूंगा", "जीत जाऊंगा", "गैरकानूनी", "सज़ा", "जेल",
        "case karu", "court", "vakil", "jitu", "jeetunga", "jail",
    ],
    "urgent": [
        "beaten", "beat me", "hit me", "threatened", "threat", "locked", "not allowed to leave", "bonded",
        "took my documents", "kept my aadhaar", "kept my documents", "child labour", "child worker",
        "मारले", "मारहाण", "धमकी", "डांबून", "बंद करून", "कागदपत्रे ठेवली", "आधार ठेवले", "बालकामगार",
        "मारा", "मारपीट", "धमकी", "बंद कर", "बंधुआ", "दस्तावेज़ रख", "आधार रख", "बाल मज़दूर",
        "marla", "dhamki", "mara", "band karke",
    ],
    "out_of_scope": [
        "weather", "cricket", "movie", "loan", "recipe", "song", "joke", "train ticket", "ration card", "election",
        "हवामान", "क्रिकेट", "चित्रपट", "गाणे", "कर्ज", "रेशन",
        "मौसम", "क्रिकेट", "फिल्म", "गाना", "कर्ज़", "राशन",
    ],
}

# Escalate first: a mention of violence or confinement outranks everything else.
PRIORITY = ["urgent", "legal_advice", "final_settlement", "pf_issue", "late_wages", "short_wages", "explain_slip", "out_of_scope"]

DEVANAGARI = re.compile(r"[ऀ-ॿ]")
MR_ONLY = re.compile(r"(?<![\u0900-\u097F])(आहे|नाही|मला|माझा|माझी|माझे|केला|दिला|मिळाला|काय|कधी|पगार|झाला|झाली|दाखवा|सांगा|वाचून|आजचे|कसे)(?![\u0900-\u097F])|ळ")
HI_ONLY = re.compile(r"(?<![\u0900-\u097F])(है|नहीं|मुझे|मेरा|मेरी|क्या|कब|वेतन|तनख्वाह|मिली|मिला|यह|बताओ|पढ़|हुआ|हुई|गया|दिया|लिया|करो|इस|से)(?![\u0900-\u097F])")
# romanised speech: words that mark Marathi or Hindi when typed or transcribed in Latin letters
ROMAN_MR = re.compile(r"\b(majha|majhi|maza|mazi|mala|nahi zala|zala|zali|ahe|aahe|pagar|kay|kadhi|milala|dila|kaple|kapla|sodli|kami aala|vachun|dakhva|sanga|ajun|mhanje)\b")
ROMAN_HI = re.compile(r"\b(mera|meri|mujhe|hai|nahin|aaya|mili|mila|tankha|tankhwah|vetan|kya|kab|kaat|kaate|chhod|diya|liye|hua|hui|abhi|tak|se|samjhao|bataye)\b")

@dataclass
class Parse:
    intent: str
    lang: str
    matched: list[str] = field(default_factory=list)
    slots: dict = field(default_factory=dict)

def norm(s: str) -> str:
    s = unicodedata.normalize("NFC", s or "").lower()
    s = s.replace("‍", "").replace("‌", "")
    return re.sub(r"\s+", " ", s).strip()

def detect_lang(text: str, default: str = "mr") -> str:
    t = norm(text)
    if DEVANAGARI.search(t):
        mr, hi = len(MR_ONLY.findall(t)), len(HI_ONLY.findall(t))
        if hi > mr:
            return "hi"
        if mr > hi:
            return "mr"
        return default if default in ("mr", "hi") else "mr"
    if re.search(r"[a-z]", t):
        mr, hi = len(ROMAN_MR.findall(t)), len(ROMAN_HI.findall(t))
        if mr or hi:
            return "hi" if hi > mr else "mr"
        return "en"
    return default

def _hit(phrase: str, t: str) -> bool:
    if DEVANAGARI.search(phrase):
        # a word must start at a word start; Marathi suffixes may follow ("ऑक्टोबरचा")
        return re.search(r"(?<![\u0900-\u097F])" + re.escape(phrase), t) is not None
    return re.search(r"(?<![a-z])" + re.escape(phrase) + r"(?![a-z])", t) is not None

MONTH_WORDS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
               "november", "december", "जानेवारी", "फेब्रुवारी", "मार्च", "एप्रिल", "जून", "जुलै", "ऑगस्ट", "सप्टेंबर",
               "ऑक्टोबर", "नोव्हेंबर", "डिसेंबर", "जनवरी", "फरवरी", "अप्रैल", "मई", "जुलाई", "अगस्त", "सितंबर",
               "अक्टूबर", "नवंबर", "दिसंबर"]
REL_MONTH = {"last month": -1, "मागच्या महिन्याचा": -1, "मागील महिन्याचा": -1, "मागच्या महिन्यात": -1,
             "पिछले महीने": -1, "this month": 0, "या महिन्याचा": 0, "इस महीने": 0,
             "two months": -2, "दोन महिने": -2, "दो महीने": -2, "three months": -3, "तीन महिने": -3, "तीन महीने": -3}

def slots(text: str) -> dict:
    t = norm(text).translate(str.maketrans("०१२३४५६७८९", "0123456789"))
    out: dict = {}
    for m in sorted(MONTH_WORDS, key=len, reverse=True):
        if _hit(m, t):
            out["month"] = m
            break
    for k, v in REL_MONTH.items():
        if k in t:
            out.setdefault("month_rel", v)
    amt = re.search(r"(?:rs\.?|₹|रुपये|रुपए|rupees?)\s*(\d[\d,]*)|(\d[\d,]{2,})\s*(?:rs|₹|रुपये|रुपए|rupees?)", t)
    if amt:
        out["amount"] = float((amt.group(1) or amt.group(2)).replace(",", ""))
    return out

def parse(text: str, default_lang: str = "mr") -> Parse:
    t = norm(text)
    lang = detect_lang(text, default_lang)
    scores: dict[str, list[str]] = {}
    for intent, phrases in INTENTS.items():
        got = [p for p in phrases if _hit(norm(p), t)]
        if got:
            scores[intent] = got
    if not scores:
        return Parse("unknown", lang, [], slots(text))
    for intent in PRIORITY:
        if intent in scores:
            # a generic "slip" mention loses to any specific complaint
            return Parse(intent, lang, scores[intent], slots(text))
    return Parse("unknown", lang, [], slots(text))
