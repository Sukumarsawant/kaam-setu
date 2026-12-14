"""Makes the labelled synthetic wage slips used by the eval: text, PDF and photo-like PNG.

Each slip starts consistent and gets zero or more injected faults. The label is the set of
checks that should flag it. Seeded, so the same files come out every time.
python -m eval.make_slips   (writes eval/slips_dev and eval/slips_test)
"""
from __future__ import annotations
import json, random
from pathlib import Path
import numpy as np, cv2

HERE = Path(__file__).parent
FIRMS = ["Shree Ganesh Textiles", "Patil Auto Components", "Sahyadri Packaging", "Deccan Plastics", "Konkan Food Products",
         "Nashik Wire Works", "Pune Precision Tools", "Om Sai Garments"]
NAMES = ["Ramesh Patil", "Sunita Jadhav", "Mohan Yadav", "Anita Shinde", "Rahul Pawar", "Kavita More", "Imran Shaikh", "Pooja Gaikwad"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
FAULTS = ["net_pay", "earnings_sum", "deductions_sum", "deduction_limit", "pay_date", "esi_rate", "epf_rate", "epf_basic_only", "uan_missing", "no_pay_date"]

def base(rng):
    basic = rng.randrange(7000, 14000, 50)
    da = rng.choice([0, rng.randrange(1000, 3500, 50)])
    hra = rng.randrange(500, 2500, 50)
    ot = rng.choice([0, 0, rng.randrange(200, 1500, 10)])
    gross = basic + da + hra + ot
    epf = round(0.12 * (basic + da))
    esi = int(np.ceil(0.0075 * gross)) if gross <= 21000 else 0
    pt = 200 if gross > 10000 else (175 if gross > 7500 else 0)
    m = rng.randrange(1, 12)
    return dict(employer=rng.choice(FIRMS), employee=rng.choice(NAMES), uan=str(rng.randrange(10**11, 10**12)),
                month=f"{MONTHS[m - 1]} 2026", pay_date=f"{rng.randrange(1, 7):02d}/{m + 1:02d}/2026",
                basic=basic, da=da, hra=hra, overtime=ot, gross=gross, epf=epf, esi=esi, pt=pt, advance=0, fine=0)

def finish(s):
    s["total_deductions"] = s["epf"] + s["esi"] + s["pt"] + s["advance"] + s["fine"]
    s["net"] = s["gross"] - s["total_deductions"]

def inject(s, fault, rng):
    if fault == "net_pay":
        s["net"] -= rng.randrange(300, 2000, 50)
    elif fault == "earnings_sum":
        s["gross"] += rng.randrange(300, 1500, 50); s["net"] = s["gross"] - s["total_deductions"]
    elif fault == "deductions_sum":
        extra = rng.randrange(200, 1200, 50); s["total_deductions"] += extra; s["net"] -= extra
    elif fault == "deduction_limit":
        s["advance"] = int(s["gross"] * 0.55); finish(s)
    elif fault == "pay_date":
        d, m, y = s["pay_date"].split("/"); s["pay_date"] = f"{rng.randrange(10, 28):02d}/{m}/{y}"
    elif fault == "esi_rate":
        s["esi"] = int(s["esi"] + rng.randrange(40, 200)); finish(s)
    elif fault == "epf_rate":
        s["epf"] = round(0.08 * (s["basic"] + s["da"])); finish(s)
    elif fault == "epf_basic_only":
        if s["da"] == 0:
            s["da"] = 2000; s["gross"] += 2000
            s["esi"] = int(np.ceil(0.0075 * s["gross"]))
        s["epf"] = round(0.12 * s["basic"]); finish(s)
    elif fault == "uan_missing":
        s["uan"] = None
    elif fault == "no_pay_date":
        s["pay_date"] = None

EXPECT = {"net_pay": "net_pay", "earnings_sum": "earnings_sum", "deductions_sum": "deductions_sum",
          "deduction_limit": "deduction_limit", "pay_date": "pay_date", "esi_rate": "esi_rate", "epf_rate": "epf_rate",
          "epf_basic_only": "epf_basic_only", "uan_missing": "uan", "no_pay_date": "pay_date"}

def text_of(s):
    L = [s["employer"], "SALARY SLIP",
         f"Employee Name: {s['employee']}" + (f"    UAN: {s['uan']}" if s["uan"] else ""),
         f"Month: {s['month']}" + (f"    Date of Payment: {s['pay_date']}" if s["pay_date"] else ""),
         f"Basic {s['basic']:,}    Employee PF {s['epf']:,}"]
    L.append((f"DA {s['da']:,}    " if s["da"] else "") + f"ESI {s['esi']:,}")
    L.append(f"HRA {s['hra']:,}    Professional Tax {s['pt']:,}")
    if s["overtime"]:
        L.append(f"Overtime {s['overtime']:,}")
    if s["advance"]:
        L.append(f"Salary Advance {s['advance']:,}")
    L += [f"Gross Earnings {s['gross']:,}    Total Deductions {s['total_deductions']:,}", f"Net Pay {s['net']:,}"]
    return "\n".join(L) + "\n"

def png_of(text, path, noisy=False, seed=0):
    lines = text.strip().split("\n")
    img = np.full((60 + 42 * len(lines), 900, 3), 255, np.uint8)
    for i, ln in enumerate(lines):
        cv2.putText(img, ln, (30, 55 + 42 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (20, 20, 20), 2, cv2.LINE_AA)
    if noisy:  # a phone photo: slight tilt, blur, uneven light and grain
        r = np.random.default_rng(seed)
        h, w = img.shape[:2]
        M = cv2.getRotationMatrix2D((w / 2, h / 2), float(r.uniform(-3, 3)), 1.0)
        img = cv2.warpAffine(img, M, (w, h), borderValue=(235, 235, 235))
        img = cv2.GaussianBlur(img, (3, 3), 0)
        grad = np.linspace(0.75, 1.0, w)[None, :, None]
        img = np.clip(img * grad + r.normal(0, 10, img.shape), 0, 255).astype(np.uint8)
    cv2.imwrite(str(path), img, [cv2.IMWRITE_JPEG_QUALITY, 80] if str(path).endswith(".jpg") else [])

def pdf_of(text, path):
    from reportlab.lib.pagesizes import A5
    from reportlab.pdfgen import canvas
    c = canvas.Canvas(str(path), pagesize=A5)
    y = 560
    for ln in text.strip().split("\n"):
        c.setFont("Helvetica", 9); c.drawString(30, y, ln); y -= 16
    c.save()

SETS = {"dev": (60, 7), "test": (80, 2027)}  # dev was used while writing the reader; test was not

def main(set_name: str):
    n, seed = SETS[set_name]
    OUT = HERE / f"slips_{set_name}"
    rng = random.Random(seed)
    OUT.mkdir(exist_ok=True)
    for p in OUT.iterdir():
        p.unlink()
    labels = []
    for i in range(n):
        s = base(rng); finish(s)
        faults = [] if i % 4 == 0 else rng.sample(FAULTS, rng.choice([1, 1, 2]))
        if "deduction_limit" in faults and "deductions_sum" in faults:
            faults.remove("deductions_sum")
        for f in sorted(faults, key=lambda f: f in ("net_pay", "deductions_sum", "earnings_sum")):
            inject(s, f, rng)
        txt = text_of(s)
        fmt = ["txt", "pdf", "png", "photo"][i % 4]
        name = f"slip_{i:03d}." + {"txt": "txt", "pdf": "pdf", "png": "png", "photo": "jpg"}[fmt]
        if fmt == "txt":
            (OUT / name).write_text(txt, encoding="utf-8")
        elif fmt == "pdf":
            pdf_of(txt, OUT / name)
        else:
            png_of(txt, OUT / name, noisy=fmt == "photo", seed=i)
        labels.append({"file": name, "format": fmt, "faults": faults, "expect": sorted({EXPECT[f] for f in faults}),
                       "truth": {k: v for k, v in s.items()}})
    (HERE / f"slips_{set_name}.json").write_text(json.dumps(labels, indent=1, ensure_ascii=False), encoding="utf-8")
    print(set_name, len(labels), "slips")

if __name__ == "__main__":
    for set_name in SETS:
        main(set_name)
