from kaamsetu import payslip
from kaamsetu.payslip import parse_text, ocr_fix, _money

SLIP = """ABC Engineering Works
Employee Name: Ramesh Patil   UAN: 100123456789
Month: October 2026   Date of Payment: 12/11/2026   Days Paid: 26
Basic 9,000   Employee PF 1,080
DA 2,500   ESI 112
HRA 1,500   Professional Tax 200
Gross Earnings 13,000   Total Deductions 1,392
Net Pay 11,608
"""

def test_reads_every_field():
    s = parse_text(SLIP)
    assert s.get("employer") == "ABC Engineering Works"
    assert s.get("uan") == "100123456789"
    assert s.get("pay_date") == "12/11/2026"
    assert (s.get("basic"), s.get("da"), s.get("hra"), s.get("gross")) == (9000, 2500, 1500, 13000)
    assert (s.get("epf"), s.get("esi"), s.get("pt"), s.get("total_deductions"), s.get("net")) == (1080, 112, 200, 1392, 11608)
    assert s.fields["net"].line.startswith("Net Pay")

def test_marathi_labels_and_digits():
    s = parse_text("मूळ वेतन ९,०००\nमहागाई भत्ता २,५००\nएकूण कमाई ११,५००\nएकूण कपात १,०८०\nनिव्वळ पगार १०,४२०")
    assert (s.get("basic"), s.get("da"), s.get("gross"), s.get("total_deductions"), s.get("net")) == (9000, 2500, 11500, 1080, 10420)

def test_hindi_labels():
    s = parse_text("मूल वेतन 8000\nकुल कटौती 960\nशुद्ध वेतन 7040")
    assert (s.get("basic"), s.get("total_deductions"), s.get("net")) == (8000, 960, 7040)

def test_ocr_fixes():
    assert ocr_fix("Basic10,900EmployeePF872") .startswith("Basic 10,900 Employee PF 872")
    assert "ESI 88" in ocr_fix("ES188")
    assert ocr_fix("0vertime 460").startswith("Overtime")
    assert _money("9.650") == 9650 and _money("7.,750") == 7750 and _money("12.50") == 12.5

def test_unlabelled_first_line_is_employer_but_title_is_not():
    assert parse_text("SALARY SLIP\nBasic 100").get("employer") is None
    assert parse_text("Sahyadri Packaging\nSALARY SLIP\nBasic 100").get("employer") == "Sahyadri Packaging"

def test_pdf_round_trip(tmp_path):
    from reportlab.pdfgen import canvas
    p = tmp_path / "s.pdf"
    c = canvas.Canvas(str(p)); y = 800
    for ln in SLIP.splitlines():
        c.drawString(30, y, ln); y -= 16
    c.save()
    s = payslip.read(p.read_bytes(), "s.pdf")
    assert s.source == "pdf" and s.get("net") == 11608
