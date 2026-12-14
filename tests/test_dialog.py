import pathlib
import datetime as dt
from kaamsetu import casefile, intents
from kaamsetu.dialog import Session, say, read_slip, set_docs
from tests.test_payslip import SLIP

def session(lang="mr"):
    return Session(lang=lang, today=dt.date(2026, 12, 14))

def test_intents_in_three_languages_and_romanised():
    assert intents.parse("माझा पगार अजून मिळाला नाही").intent == "late_wages"
    assert intents.parse("मेरा पीएफ जमा नहीं हुआ").intent == "pf_issue"
    assert intents.parse("They deducted too much from my salary").intent == "short_wages"
    p = intents.parse("mera pf nahi aaya")
    assert (p.intent, p.lang) == ("pf_issue", "hi")

def test_month_inside_another_word_is_not_a_month():
    assert intents.slots("पगार अजून मिळाला नाही").get("month") is None   # "अजून" contains "जून"
    assert intents.slots("ऑक्टोबरचा पगार")["month"] == "ऑक्टोबर"

def test_asks_only_missing_facts_and_keeps_context():
    s = session()
    r = say(s, "माझा पगार उशिरा आला")
    assert r["ask"] == "month"
    r = say(s, "मागच्या महिन्याचा")
    assert r["ask"] == "employer" and s.known["month"] == "November 2026"
    r = say(s, "ABC Engineering")
    assert r["casefile"] and s.lang == "mr"              # a company name does not switch language
    assert "COW-17" in r["sources"]

def test_month_given_when_asked_for_employer_is_kept():
    s = session()
    say(s, "पगार कमी आला")
    s.pending = "employer"
    r = say(s, "ऑक्टोबर")
    assert s.known["month"].startswith("ऑक्टोबर") and r["ask"] == "employer"

def test_slip_fills_facts_and_findings_reach_the_case_file():
    s = session()
    read_slip(s, SLIP.encode(), "slip.txt")
    r = say(s, "पगार कमी आला")
    cf = r["casefile"]
    assert cf["pathway"] == "short_wages"
    assert {f["check"] for f in cf["findings"]} >= {"pay_date", "epf_basic_only", "esi_rate"}
    assert "मालकाला पत्र" == cf["draft"]["kind"]
    assert "ABC Engineering Works" in cf["draft"]["body"]
    r = set_docs(s, {"bank_record": True})
    assert r["casefile"]["missing"] == []

def test_pf_route_needs_uan_and_mobile():
    s = session("hi")
    assert say(s, "मेरा पीएफ जमा नहीं हुआ")["ask"] == "uan"
    assert say(s, "123")["ask"] == "uan"                 # not 12 digits: asked again
    assert say(s, "100123456789")["ask"] == "month"
    cf = say(s, "नवंबर")["casefile"]
    assert "EPFIGMS" in [x["id"] for x in cf["sources"]]
    assert any("मोबाइल" in m for m in cf["missing"])

def test_legal_advice_is_refused_and_urgent_is_escalated():
    s = session()
    r = say(s, "मी कोर्टात जिंकेन का")
    assert r["intent"] == "legal_advice" and "COW-45" in r["sources"]
    assert say(s, "मालकाने मला मारहाण केली")["intent"] == "urgent"
    assert "112" in say(s, "They threatened me")["text"]

def test_out_of_scope_and_unknown():
    s = session("en")
    assert say(s, "Tell me a joke")["intent"] == "out_of_scope"
    assert say(s, "hmm")["intent"] == "unknown"

def test_unreadable_slip():
    s = session()
    assert read_slip(s, b"hello", "x.txt")["intent"] == "slip_unreadable"

def test_every_pathway_builds_in_every_language():
    for p in casefile.PATHWAYS:
        for lang in ("mr", "hi", "en"):
            cf = casefile.build(p, lang, {}, {}, [])
            assert cf.missing and cf.draft["body"] and cf.sources


def test_bare_month_updates_open_case():
    from kaamsetu import dialog, payslip
    s = dialog.Session(lang="mr")
    dialog.read_slip(s, open(pathlib.Path(__file__).parent / "fixtures" / "sample_slip.txt", "rb").read(), "slip.txt")
    dialog.say(s, "माझा पगार कमी आला")
    r = dialog.say(s, "सप्टेंबर")
    assert r["intent"] != "unknown"
    assert s.known["month"].startswith("सप्टेंबर")
