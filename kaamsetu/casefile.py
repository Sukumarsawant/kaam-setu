"""Service-readiness case file: which route, what is missing, what to do next, and drafts.

The case file never decides eligibility or outcome. It lists the route the information pack
describes, checks which documents and facts the worker has, and drafts a letter they can
edit and send themselves. Kaam Setu sends nothing.
"""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from . import pack
from .texts import finding_text

L = lambda en, mr, hi: {"en": en, "mr": mr, "hi": hi}

DOCS = {
    "wage_slip": L("Wage slip", "पगार स्लिप", "वेतन पर्ची"),
    "bank_record": L("Bank passbook or statement showing what was paid", "जमा झालेला पगार दाखवणारे बँक पासबुक किंवा स्टेटमेंट", "जमा हुआ वेतन दिखाने वाली बैंक पासबुक या स्टेटमेंट"),
    "id_card": L("Employee ID card or appointment letter", "कर्मचारी ओळखपत्र किंवा नेमणूक पत्र", "कर्मचारी पहचान पत्र या नियुक्ति पत्र"),
    "attendance": L("Attendance record for the month", "त्या महिन्याची हजेरी नोंद", "उस महीने का हाज़िरी रिकॉर्ड"),
    "leaving_letter": L("Resignation or termination letter", "राजीनामा किंवा कामावरून काढल्याचे पत्र", "इस्तीफ़ा या नौकरी से निकालने का पत्र"),
    "uan": L("UAN (Universal Account Number)", "यूएएन (युनिव्हर्सल अकाउंट नंबर)", "यूएएन (यूनिवर्सल अकाउंट नंबर)"),
    "uan_mobile": L("Mobile phone linked to your UAN, for the OTP", "ओटीपीसाठी यूएएनशी जोडलेला मोबाइल", "ओटीपी के लिए यूएएन से जुड़ा मोबाइल"),
}

FACTS = {
    "employer": L("Employer's name", "मालकाचे किंवा कंपनीचे नाव", "नियोक्ता या कंपनी का नाम"),
    "month": L("Month of the wages", "पगाराचा महिना", "वेतन का महीना"),
    "left_date": L("Date you left the job", "नोकरी सोडल्याची तारीख", "नौकरी छोड़ने की तारीख"),
    "uan": DOCS["uan"],
}

AUTHORITY_WAGES = L("The authority appointed under the Code on Wages (ask at your nearest labour office)",
                    "वेतन संहितेखाली नेमलेले प्राधिकरण (जवळच्या कामगार कार्यालयात विचारा)",
                    "वेतन संहिता के तहत नियुक्त प्राधिकारी (नज़दीकी श्रम कार्यालय में पूछें)")
AUTHORITY_PF = L("EPFO, through the EPFiGMS grievance portal or the UMANG app",
                 "ईपीएफओ, ईपीएफआयजीएमएस तक्रार पोर्टल किंवा उमंग ॲपद्वारे",
                 "ईपीएफओ, ईपीएफआईजीएमएस शिकायत पोर्टल या उमंग ऐप के ज़रिए")

STEP_EMPLOYER = L("Ask the employer in writing, and keep a copy.", "मालकाकडे लेखी विचारा, आणि त्याची प्रत ठेवा.", "नियोक्ता से लिखित में पूछें, और उसकी प्रति रखें।")
STEP_CLAIM = L("If it is not sorted out, file a claim with the authority within three years.",
               "प्रश्न सुटला नाही तर तीन वर्षांच्या आत प्राधिकरणाकडे दावा दाखल करा.",
               "मामला न सुलझे तो तीन वर्ष के भीतर प्राधिकारी के पास दावा दाखिल करें।")
STEP_PASSBOOK = L("Check your PF passbook to see which months were credited.", "कोणत्या महिन्यांचा पीएफ जमा झाला ते पीएफ पासबुकमध्ये पाहा.", "कौन से महीनों का पीएफ जमा हुआ, पीएफ पासबुक में देखें।")
STEP_EPFIGMS = L("File a grievance on EPFiGMS with your UAN and note the registration number you get.",
                 "यूएएन वापरून ईपीएफआयजीएमएस वर तक्रार करा आणि मिळालेला नोंदणी क्रमांक लिहून ठेवा.",
                 "यूएएन से ईपीएफआईजीएमएस पर शिकायत करें और मिला पंजीकरण नंबर लिख लें।")

PATHWAYS = {
    "late_wages": dict(title=L("Wages not paid on time", "पगार वेळेवर मिळाला नाही", "वेतन समय पर नहीं मिला"),
                       sources=["COW-17", "PIB-WAGESLIP", "COW-45"], steps=[STEP_EMPLOYER, STEP_CLAIM],
                       facts=["month", "employer"], docs=["wage_slip", "bank_record", "id_card", "attendance"],
                       required_docs=["bank_record", "id_card"], authority=AUTHORITY_WAGES, draft="employer_letter"),
    "short_wages": dict(title=L("Less wages or a wrong deduction", "कमी पगार किंवा चुकीची कपात", "कम वेतन या गलत कटौती"),
                        sources=["COW-18", "COW-45"], steps=[STEP_EMPLOYER, STEP_CLAIM],
                        facts=["month", "employer"], docs=["wage_slip", "bank_record", "id_card", "attendance"],
                        required_docs=["wage_slip", "bank_record"], authority=AUTHORITY_WAGES, draft="employer_letter"),
    "final_settlement": dict(title=L("Dues after leaving the job", "नोकरी सोडल्यानंतरची थकबाकी", "नौकरी छोड़ने के बाद बकाया"),
                             sources=["COW-17-2", "COW-45"], steps=[STEP_EMPLOYER, STEP_CLAIM],
                             facts=["employer", "left_date"], docs=["leaving_letter", "wage_slip", "bank_record", "id_card"],
                             required_docs=["leaving_letter", "bank_record"], authority=AUTHORITY_WAGES, draft="employer_letter"),
    "pf_issue": dict(title=L("PF deducted but not credited", "पीएफ कापला पण जमा झाला नाही", "पीएफ कटा पर जमा नहीं हुआ"),
                     sources=["EPF-6", "EPFIGMS"], steps=[STEP_PASSBOOK, STEP_EPFIGMS],
                     facts=["uan", "month"], docs=["uan", "uan_mobile", "wage_slip"],
                     required_docs=["uan", "uan_mobile"], authority=AUTHORITY_PF, draft="epfigms_text"),
}

WAGE_CHECKS = {"net_pay", "earnings_sum", "deductions_sum", "deduction_limit", "pay_date", "esi_rate"}
PF_CHECKS = {"epf_rate", "epf_basic_only", "uan"}
RELEVANT = {"late_wages": {"pay_date", "net_pay"}, "short_wages": WAGE_CHECKS | PF_CHECKS - {"uan"},
            "final_settlement": WAGE_CHECKS, "pf_issue": PF_CHECKS}

DRAFT_NOTE = L("Draft for you to check, change and send yourself. Kaam Setu does not send anything and this is not legal advice.",
               "हा मसुदा तुम्ही तपासून, बदलून स्वतः पाठवायचा आहे. काम सेतू काहीही पाठवत नाही आणि हा कायदेशीर सल्ला नाही.",
               "यह मसौदा आप जांचकर, बदलकर खुद भेजें। काम सेतु कुछ नहीं भेजता और यह कानूनी सलाह नहीं है।")

LETTER = {
    "en": "To,\n{employer}\n\nSubject: {title}, {month}\n\nI work at {employer}. {issue}\n{points}\nI request you to look into this and reply in writing.\n\nName: {name}\nDate: ____________",
    "mr": "प्रति,\n{employer}\n\nविषय: {title}, {month}\n\nमी {employer} येथे काम करतो/करते. {issue}\n{points}\nकृपया याची दखल घेऊन मला लेखी उत्तर द्यावे, ही विनंती.\n\nनाव: {name}\nतारीख: ____________",
    "hi": "सेवा में,\n{employer}\n\nविषय: {title}, {month}\n\nमैं {employer} में काम करता/करती हूं। {issue}\n{points}\nकृपया इस पर ध्यान देकर मुझे लिखित उत्तर दें।\n\nनाम: {name}\nतारीख: ____________",
}
ISSUE = {
    "late_wages": L("My wages for {month} have not been paid on time.", "माझा {month} चा पगार वेळेवर मिळालेला नाही.", "मेरा {month} का वेतन समय पर नहीं मिला है।"),
    "short_wages": L("My wage slip for {month} shows the following:", "माझ्या {month} च्या पगार स्लिपवर पुढील गोष्टी दिसतात:", "मेरी {month} की वेतन पर्ची में ये बातें दिखती हैं:"),
    "final_settlement": L("I left the job on {left_date} and my dues have not been paid.", "मी {left_date} रोजी नोकरी सोडली आणि माझी थकबाकी अजून मिळालेली नाही.", "मैंने {left_date} को नौकरी छोड़ी और मेरा बकाया अभी तक नहीं मिला है।"),
}
EPFIGMS_TEXT = L(
    "UAN: {uan}\nEstablishment: {employer}\nPF has been deducted from my wages for {month} but I cannot see it credited in my PF passbook. Please look into the credit of my contribution.",
    "यूएएन: {uan}\nआस्थापना: {employer}\nमाझ्या {month} च्या पगारातून पीएफ कापला गेला आहे पण तो माझ्या पीएफ पासबुकमध्ये जमा झालेला दिसत नाही. कृपया माझे योगदान जमा झाले का ते पाहावे.",
    "यूएएन: {uan}\nप्रतिष्ठान: {employer}\nमेरे {month} के वेतन से पीएफ कटा है पर यह मेरी पीएफ पासबुक में जमा नहीं दिखता। कृपया मेरे अंशदान के जमा होने की जांच करें।",
)
BLANK = "____________"

@dataclass
class CaseFile:
    pathway: str
    lang: str
    title: str
    authority: str
    steps: list[str]
    facts: list[dict]
    documents: list[dict]
    missing: list[str]
    next_action: str
    findings: list[dict]
    sources: list[dict]
    draft: dict = field(default_factory=dict)

    def to_dict(self):
        return asdict(self)

def build(pathway: str, lang: str, known: dict, have_docs: dict, findings: list) -> CaseFile:
    p = PATHWAYS[pathway]
    lang = lang if lang in ("en", "mr", "hi") else "mr"
    facts = [{"key": k, "label": FACTS[k][lang], "value": known.get(k)} for k in p["facts"]]
    docs = [{"key": d, "label": DOCS[d][lang], "have": have_docs.get(d), "required": d in p["required_docs"]}
            for d in p["docs"]]
    missing = [f["label"] for f in facts if not f["value"]] + \
              [d["label"] for d in docs if d["required"] and d["have"] is not True]
    if missing:
        nxt = {"en": "Next: get {x}.", "mr": "पुढचे पाऊल: {x} मिळवा.", "hi": "अगला कदम: {x} जुटाएं।"}[lang].format(x=missing[0])
    else:
        nxt = {"en": "Next: ", "mr": "पुढचे पाऊल: ", "hi": "अगला कदम: "}[lang] + p["steps"][0][lang]
    asks = [f for f in findings if f.kind in ("ask", "missing") and f.check in RELEVANT[pathway]]
    sources = []
    for sid in list(dict.fromkeys(p["sources"] + [c for f in asks for c in f.cites if not c.startswith("slip:")])):
        s = pack.source(sid)
        sources.append({"id": sid, "title": s["title"], "authority": s["authority"], "url": s["url"],
                        "quote": s["quote"], "summary": s.get(lang) or s["en"]})
    cf = CaseFile(pathway, lang, p["title"][lang], p["authority"][lang], [s[lang] for s in p["steps"]], facts, docs,
                  missing, nxt, [{"text": finding_text(f, lang), **f.to_dict()} for f in asks], sources)
    cf.draft = draft(pathway, lang, known, asks)
    return cf

import re as _re
_PACK_WORDS = {"en": " in the pack", "mr": "माहिती संचातील ", "hi": "सूचना संग्रह में "}

def letter_point(f, lang: str) -> str:
    """A finding as a plain statement for a letter: drop the closing advice sentence
    ("Worth asking the employer.") and the mention of the information pack."""
    text = finding_text(f, lang).replace(_PACK_WORDS[lang], "")
    parts = [p for p in _re.split(r"(?<=[.।])\s+", text) if p]
    return " ".join(parts[:-1]) if len(parts) > 1 else text

def draft(pathway: str, lang: str, known: dict, asks: list) -> dict:
    p = PATHWAYS[pathway]
    v = lambda k: known.get(k) or BLANK
    if p["draft"] == "epfigms_text":
        body = EPFIGMS_TEXT[lang].format(uan=v("uan"), employer=v("employer"), month=v("month"))
        kind = {"en": "Text for the EPFiGMS grievance form", "mr": "ईपीएफआयजीएमएस तक्रार अर्जासाठी मजकूर", "hi": "ईपीएफआईजीएमएस शिकायत फ़ॉर्म के लिए पाठ"}[lang]
    else:
        points = "\n".join("- " + letter_point(f, lang) for f in asks if f.kind == "ask")
        issue = ISSUE[pathway][lang].format(month=v("month"), left_date=v("left_date"))
        body = LETTER[lang].format(employer=v("employer"), title=p["title"][lang], month=v("month"), issue=issue,
                                   points=points, name=v("name"))
        kind = {"en": "Letter to the employer", "mr": "मालकाला पत्र", "hi": "नियोक्ता को पत्र"}[lang]
    return {"kind": kind, "note": DRAFT_NOTE[lang], "body": body}
