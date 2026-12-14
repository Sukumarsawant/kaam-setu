from fastapi.testclient import TestClient
from kaamsetu import guard, llm, pack
from kaamsetu.api import app
from tests.test_payslip import SLIP

def test_pack_is_complete():
    p = pack.load()
    for s in p["sources"]:
        assert s["url"].startswith("https://") and s["quote"] and s["en"] and s["mr"] and s["hi"]

def test_verifier():
    src = "Net pay is 11,608 [COW-17]."
    assert guard.verify_text("Net pay is 11,608.", src) == []
    assert guard.verify_text("Net pay is 11,608, not 12,000.", src)
    assert guard.verify_text("See [COW-99].", src)
    assert guard.verify_text("You will win this case.", src)
    assert guard.verify_text("तुम्ही जिंकाल.", src)

def test_llm_rewrite_is_kept_only_when_it_passes():
    src = "Deductions are 60.0% of gross."
    assert llm.simplify(src, "en", call=lambda p: "60.0% of your pay was cut.") == ("60.0% of your pay was cut.", "used")
    assert llm.simplify(src, "en", call=lambda p: "70% was cut, you will win.")[1] == "rejected"
    assert llm.simplify(src, "en", call=lambda p: 1 / 0)[1] == "error"
    assert llm.simplify(src, "en")[1] == "off"

def test_api_flow():
    c = TestClient(app)
    st = c.get("/api/status").json()
    assert st["speech"] == "browser" and st["sources"] == 8
    sid = c.post("/api/session", json={"lang": "mr"}).json()["id"]
    r = c.post("/api/slip", data={"id": sid}, files={"file": ("slip.txt", SLIP.encode(), "text/plain")}).json()
    assert r["intent"] == "slip_read" and "slip:net" in r["sources"]
    r = c.post("/api/say", json={"id": sid, "text": "पगार कमी आला"}).json()
    assert r["casefile"]["pathway"] == "short_wages"
    r = c.post("/api/documents", json={"id": sid, "have": {"bank_record": True}}).json()
    assert r["casefile"]["missing"] == []
    assert len(c.get(f"/api/log/{sid}").json()) == 3
    assert c.post("/api/stt", files={"file": ("a.wav", b"x")}).status_code == 503
    c.delete(f"/api/session/{sid}")
    assert c.post("/api/say", json={"id": sid, "text": "hi"}).status_code == 404

def test_web_page_served():
    c = TestClient(app)
    assert "Kaam Setu" in c.get("/").text
    assert c.get("/static/app.js").status_code == 200
