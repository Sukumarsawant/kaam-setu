"""Deterministic wage-slip checks.

Each check reads only fields printed on the slip and compares them with the slip itself or
with a rule quoted in the information pack. A finding never says the law was broken: the
strongest wording is "worth asking about", with the quote and the authority to ask.

kinds:  ok            the slip is consistent on this point
        ask           worth asking the employer or the authority about
        missing       the slip does not print something this check needs
"""
from __future__ import annotations
import datetime as dt, re
from dataclasses import dataclass, field, asdict
from .payslip import Payslip, EARNINGS, DEDUCTIONS

TOL = 1.0  # rupees: rounding on printed slips

@dataclass
class Finding:
    check: str
    kind: str
    params: dict = field(default_factory=dict)
    cites: list[str] = field(default_factory=list)  # pack ids, or "slip:<field>"

    def to_dict(self):
        return asdict(self)

MONTHS = {
    **{m: i + 1 for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july",
                                        "august", "september", "october", "november", "december"])},
    **{m[:3]: i + 1 for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july",
                                            "august", "september", "october", "november", "december"])},
    "sept": 9,
    # Marathi
    "जानेवारी": 1, "फेब्रुवारी": 2, "मार्च": 3, "एप्रिल": 4, "मे": 5, "जून": 6, "जुलै": 7,
    "ऑगस्ट": 8, "सप्टेंबर": 9, "ऑक्टोबर": 10, "नोव्हेंबर": 11, "डिसेंबर": 12,
    # Hindi
    "जनवरी": 1, "फरवरी": 2, "अप्रैल": 4, "मई": 5, "जुलाई": 7, "अगस्त": 8, "सितंबर": 9,
    "अक्टूबर": 10, "नवंबर": 11, "दिसंबर": 12,
}

def parse_month(s: str | None) -> tuple[int, int] | None:
    """'October 2026', 'Oct-2026', '10/2026', 'ऑक्टोबर २०२६' -> (2026, 10)."""
    if not s:
        return None
    t = str(s).lower().translate(str.maketrans("०१२३४५६७८९", "0123456789"))
    y = re.search(r"(20\d\d)", t)
    if not y:
        return None
    year = int(y.group(1))
    m = re.search(r"\b(\d{1,2})\s*[/\-.]\s*20\d\d", t)
    if m and 1 <= int(m.group(1)) <= 12:
        return year, int(m.group(1))
    for name, num in sorted(MONTHS.items(), key=lambda kv: -len(kv[0])):
        if re.search(r"(?<![a-z])" + re.escape(name) + r"(?![a-z])", t):
            return year, num
    return None

def parse_date(s: str | None) -> dt.date | None:
    """dd/mm/yyyy, dd-mm-yyyy, dd.mm.yyyy, or yyyy-mm-dd. Indian slips are day first."""
    if not s:
        return None
    t = str(s).translate(str.maketrans("०१२३४५६७८९", "0123456789"))
    m = re.search(r"(20\d\d)-(\d{1,2})-(\d{1,2})", t)
    try:
        if m:
            return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        m = re.search(r"(\d{1,2})[/\-.](\d{1,2})[/\-.](20\d\d)", t)
        if m:
            return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    except ValueError:
        return None
    return None

def _sum(slip: Payslip, keys) -> tuple[float, list[str]]:
    got = [(k, slip.get(k)) for k in keys if isinstance(slip.get(k), (int, float))]
    return sum(v for _, v in got), [k for k, _ in got]

def _rs(x: float) -> str:
    return f"{x:,.0f}" if abs(x - round(x)) < 0.005 else f"{x:,.2f}"

def check_earnings_sum(slip: Payslip) -> Finding | None:
    gross = slip.get("gross")
    total, keys = _sum(slip, EARNINGS)
    if not isinstance(gross, (int, float)) or not keys:
        return None
    cites = [f"slip:{k}" for k in keys] + ["slip:gross"]
    if abs(total - gross) <= TOL:
        return Finding("earnings_sum", "ok", {"sum": _rs(total), "gross": _rs(gross)}, cites)
    return Finding("earnings_sum", "ask", {"sum": _rs(total), "gross": _rs(gross), "diff": _rs(gross - total)}, cites)

def check_deductions_sum(slip: Payslip) -> Finding | None:
    tot = slip.get("total_deductions")
    total, keys = _sum(slip, DEDUCTIONS)
    if not isinstance(tot, (int, float)) or not keys:
        return None
    cites = [f"slip:{k}" for k in keys] + ["slip:total_deductions"]
    if abs(total - tot) <= TOL:
        return Finding("deductions_sum", "ok", {"sum": _rs(total), "total": _rs(tot)}, cites)
    return Finding("deductions_sum", "ask", {"sum": _rs(total), "total": _rs(tot), "diff": _rs(tot - total)}, cites)

def _total_deductions(slip: Payslip) -> tuple[float | None, list[str]]:
    tot = slip.get("total_deductions")
    if isinstance(tot, (int, float)):
        return tot, ["slip:total_deductions"]
    total, keys = _sum(slip, DEDUCTIONS)
    return (total, [f"slip:{k}" for k in keys]) if keys else (None, [])

def check_net(slip: Payslip) -> Finding | None:
    gross, net = slip.get("gross"), slip.get("net")
    ded, dcites = _total_deductions(slip)
    if not all(isinstance(x, (int, float)) for x in (gross, net)) or ded is None:
        return None
    cites = ["slip:gross"] + dcites + ["slip:net"]
    expect = gross - ded
    if abs(expect - net) <= TOL:
        return Finding("net_pay", "ok", {"gross": _rs(gross), "ded": _rs(ded), "net": _rs(net)}, cites)
    return Finding("net_pay", "ask", {"gross": _rs(gross), "ded": _rs(ded), "expect": _rs(expect),
                                      "net": _rs(net), "short": _rs(expect - net)}, cites)

def check_deduction_limit(slip: Payslip) -> Finding | None:
    gross = slip.get("gross")
    ded, dcites = _total_deductions(slip)
    if not isinstance(gross, (int, float)) or gross <= 0 or ded is None:
        return None
    pct = 100.0 * ded / gross
    cites = ["slip:gross"] + dcites + ["COW-18"]
    kind = "ask" if pct > 50.0 + 1e-9 else "ok"
    return Finding("deduction_limit", kind, {"pct": f"{pct:.1f}", "ded": _rs(ded), "gross": _rs(gross)}, cites)

def check_pay_date(slip: Payslip) -> Finding | None:
    ym, paid = parse_month(slip.get("month")), parse_date(slip.get("pay_date"))
    if ym is None:
        return None
    if paid is None:
        return Finding("pay_date", "missing", {}, ["slip:month", "PIB-WAGESLIP", "COW-17"])
    y, m = ym
    ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)
    deadline = dt.date(ny, nm, 7)
    cites = ["slip:month", "slip:pay_date", "COW-17"]
    params = {"paid": paid.strftime("%d/%m/%Y"), "deadline": deadline.strftime("%d/%m/%Y")}
    if paid < dt.date(y, m, 1):
        return None  # date cannot belong to this month; do not guess
    if paid <= deadline:
        return Finding("pay_date", "ok", params, cites)
    params["late_days"] = (paid - deadline).days
    return Finding("pay_date", "ask", params, cites)

def check_esi(slip: Payslip) -> Finding | None:
    esi, gross = slip.get("esi"), slip.get("gross")
    if not isinstance(esi, (int, float)) or not isinstance(gross, (int, float)) or esi <= 0:
        return None
    # When the earnings lines do not add up to the printed gross, the printed gross is itself in
    # question (earnings_sum says so); work from the lines instead of flagging ESI as well.
    lines, keys = _sum(slip, EARNINGS)
    if keys and abs(lines - gross) > TOL:
        gross = lines
    expect = 0.0075 * gross
    cites = ["slip:esi", "slip:gross", "ESIC-RATE"]
    # ESIC rounds the employee share up to the next rupee; allow that plus a rupee.
    if abs(esi - expect) <= 2.0:
        return Finding("esi_rate", "ok", {"esi": _rs(esi), "expect": f"{expect:.2f}"}, cites)
    return Finding("esi_rate", "ask", {"esi": _rs(esi), "expect": f"{expect:.2f}", "gross": _rs(gross)}, cites)

EPF_CEILINGS = (15000.0,)  # the long-standing statutory wage ceiling; a newer one is not verified

def check_epf(slip: Payslip) -> Finding | None:
    epf, basic = slip.get("epf"), slip.get("basic")
    if not isinstance(epf, (int, float)) or not isinstance(basic, (int, float)) or epf <= 0:
        return None
    da = slip.get("da") if isinstance(slip.get("da"), (int, float)) else 0.0
    wage = basic + da
    cites = ["slip:epf", "slip:basic"] + (["slip:da"] if da else []) + ["EPF-6"]
    candidates = []
    for rate in (0.12, 0.10):
        candidates.append(rate * wage)
        for c in EPF_CEILINGS:
            if wage > c:
                candidates.append(rate * c)
    best = min(candidates, key=lambda x: abs(x - epf))
    params = {"epf": _rs(epf), "wage": _rs(wage), "pct": f"{100 * epf / wage:.1f}" if wage else "?"}
    if abs(best - epf) <= 2.0:
        return Finding("epf_rate", "ok", params, cites)
    if da and any(abs(r * basic - epf) <= 2.0 for r in (0.12, 0.10)):
        params["basic"] = _rs(basic)
        params["da"] = _rs(da)
        return Finding("epf_basic_only", "ask", params, cites)
    return Finding("epf_rate", "ask", params, cites)

def check_uan(slip: Payslip) -> Finding | None:
    if not isinstance(slip.get("epf"), (int, float)) or slip.get("epf") <= 0:
        return None
    if slip.get("uan"):
        return Finding("uan", "ok", {"uan": str(slip.get("uan"))}, ["slip:uan", "EPFIGMS"])
    return Finding("uan", "missing", {}, ["slip:epf", "EPFIGMS"])

CHECKS = [check_net, check_earnings_sum, check_deductions_sum, check_deduction_limit,
          check_pay_date, check_epf, check_esi, check_uan]

def run(slip: Payslip) -> list[Finding]:
    out = []
    for c in CHECKS:
        f = c(slip)
        if f is not None:
            out.append(f)
    return out
