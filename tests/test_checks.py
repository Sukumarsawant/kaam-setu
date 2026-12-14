import datetime as dt
from kaamsetu.payslip import parse_text
from kaamsetu import checks
from tests.test_payslip import SLIP

def kinds(text):
    return {f.check: f.kind for f in checks.run(parse_text(text))}

def test_sample_slip():
    k = kinds(SLIP)
    assert k["net_pay"] == "ok" and k["earnings_sum"] == "ok" and k["deductions_sum"] == "ok"
    assert k["pay_date"] == "ask"          # paid 12 Nov for October: after the 7th
    assert k["epf_basic_only"] == "ask"    # 12% of basic, not of basic + DA
    assert k["esi_rate"] == "ask"          # 112 is not 0.75% of 13,000
    assert k["uan"] == "ok"

def test_net_shortfall_is_cited_to_the_slip():
    f = [x for x in checks.run(parse_text(SLIP.replace("Net Pay 11,608", "Net Pay 10,608"))) if x.check == "net_pay"][0]
    assert f.kind == "ask" and f.params["short"] == "1,000"
    assert f.cites == ["slip:gross", "slip:total_deductions", "slip:net"]

def test_deduction_limit_cites_the_code():
    text = "Gross Earnings 10,000\nSalary Advance 6,000\nTotal Deductions 6,000\nNet Pay 4,000"
    f = [x for x in checks.run(parse_text(text)) if x.check == "deduction_limit"][0]
    assert f.kind == "ask" and f.params["pct"] == "60.0" and "COW-18" in f.cites

def test_pay_date_rules():
    assert checks.parse_month("ऑक्टोबर २०२६") == (2026, 10)
    assert checks.parse_month("12/2026") == (2026, 12)
    assert checks.parse_date("07/01/2027") == dt.date(2027, 1, 7)
    ok = "Month: December 2026\nDate of Payment: 07/01/2027\nNet Pay 100\nGross 100"
    assert kinds(ok)["pay_date"] == "ok"
    assert kinds("Month: December 2026\nNet Pay 100")["pay_date"] == "missing"

def test_epf_ceiling_and_rates():
    assert kinds("Basic 20,000\nEmployee PF 1,800")["epf_rate"] == "ok"   # 12% of 15,000
    assert kinds("Basic 10,000\nEmployee PF 1,000")["epf_rate"] == "ok"   # 10%
    assert kinds("Basic 10,000\nEmployee PF 700")["epf_rate"] == "ask"

def test_uan_missing():
    assert kinds("Basic 10,000\nEmployee PF 1,200")["uan"] == "missing"

def test_esi_uses_earnings_lines_when_gross_is_wrong():
    text = "Basic 10,000\nHRA 2,000\nGross Earnings 13,000\nESI 90"
    k = kinds(text)
    assert k["earnings_sum"] == "ask" and k["esi_rate"] == "ok"
