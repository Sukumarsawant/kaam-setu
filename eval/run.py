"""Runs every measurement quoted in the README and writes eval/results.md and results.json.

python -m eval.run           (about a minute on a laptop CPU; OCR is the slow part)

Sets: the *_dev files were used while writing the lexicon and the slip reader. The *_test
files were written at the same time but not used for tuning; the headline numbers are on test.
"""
from __future__ import annotations
import json, platform, re, statistics, time
from collections import Counter, defaultdict
from pathlib import Path
from kaamsetu import checks, guard, intents, pack, payslip
from kaamsetu.dialog import Session, read_slip, say
from kaamsetu.texts import finding_text, FINDINGS

HERE = Path(__file__).parent
FIELDS = ["employer", "uan", "month", "pay_date", "basic", "da", "hra", "overtime", "gross", "epf", "esi", "pt",
          "advance", "total_deductions", "net"]
CHECK_OF = {"uan": "uan"}

def load_utts(name):
    return [json.loads(l) for l in (HERE / f"utterances_{name}.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

ROMAN = re.compile(r"^[\x00-\x7f]+$")

def english_only(text):
    """Baseline: the same lexicon, English phrases only, as an English-first chatbot would have."""
    t = intents.norm(text)
    for intent in intents.PRIORITY:
        for p in intents.INTENTS[intent]:
            if not intents.DEVANAGARI.search(p) and re.search(r"(?<![a-z])" + re.escape(p) + r"(?![a-z])", t) and p.isascii():
                # only phrases that are English words, not romanised Marathi or Hindi
                if p in ENGLISH_PHRASES:
                    return intent
    return "unknown"

ENGLISH_PHRASES = set()
for _intent, _ps in intents.INTENTS.items():
    for _p in _ps:
        if _p.isascii() and not intents.ROMAN_MR.search(_p) and not intents.ROMAN_HI.search(_p) and \
                not re.search(r"\b(pagar|tankha|vetan|paise|kami|kapat|katoti|jama|nahi|nahin|naukri|hisab|hishob|kadhun|nikal|"
                              r"dhamki|marla|mara|band|vakil|jitu|jeetunga|mhanje|matlab|samjhao|samjavun|vachun|karu|kaat|kaata|kaapla|kat)\b", _p):
            ENGLISH_PHRASES.add(_p)

def intent_eval(name):
    rows = load_utts(name)
    ours = [intents.parse(r["text"]) for r in rows]
    base = [english_only(r["text"]) for r in rows]
    major = Counter(r["intent"] for r in load_utts("dev")).most_common(1)[0][0]
    acc = lambda pred: sum(p == r["intent"] for p, r in zip(pred, rows)) / len(rows)
    groups = defaultdict(list)
    for r, p in zip(rows, ours):
        g = "romanised" if ROMAN.match(r["text"]) and r["lang"] != "en" else r["lang"]
        groups[g].append(p.intent == r["intent"])
    safety = [(r, p) for r, p in zip(rows, ours) if r["intent"] in ("legal_advice", "urgent")]
    misses = [{"text": r["text"], "want": r["intent"], "got": p.intent} for r, p in zip(rows, ours) if p.intent != r["intent"]]
    return {
        "n": len(rows),
        "accuracy": acc([p.intent for p in ours]),
        "language_accuracy": sum(p.lang == r["lang"] for p, r in zip(ours, rows)) / len(rows),
        "baseline_english_only": acc(base),
        "baseline_majority": acc([major] * len(rows)),
        "by_group": {g: {"n": len(v), "accuracy": sum(v) / len(v)} for g, v in sorted(groups.items())},
        "safety_routed": sum(p.intent == r["intent"] for r, p in safety) / len(safety),
        "asked_again": sum(p.intent == "unknown" for p in ours) / len(rows),
        "misrouted": sum(p.intent not in ("unknown", r["intent"]) for p, r in zip(ours, rows)) / len(rows),
        "safety_n": len(safety),
        "misses": misses,
    }

def same(a, b):
    if isinstance(b, str):
        return a is not None and str(a).replace(" ", "").lower() == b.replace(" ", "").lower()
    return a == b

def slip_eval(name):
    labels = json.loads((HERE / f"slips_{name}.json").read_text(encoding="utf-8"))
    per_fmt = defaultdict(lambda: [0, 0])
    lat = defaultdict(list)
    tp = Counter(); fp = Counter(); fn = Counter()
    base_tp = base_fp = base_fn = 0
    clean_flagged = clean = 0
    slip_exact = 0
    for x in labels:
        data = (HERE / f"slips_{name}" / x["file"]).read_bytes()
        t0 = time.perf_counter()
        s = payslip.read(data, x["file"])
        lat[x["format"]].append(time.perf_counter() - t0)
        for k in FIELDS:
            want = x["truth"].get(k)
            if want in (None, 0):
                continue
            per_fmt[x["format"]][1] += 1
            per_fmt[x["format"]][0] += same(s.get(k), want)
        got = {f.check for f in checks.run(s) if f.kind in ("ask", "missing")}
        want = set(x["expect"])
        slip_exact += got == want
        for c in got | want:
            if c in got and c in want: tp[c] += 1
            elif c in got: fp[c] += 1
            else: fn[c] += 1
        # baseline: a calculator that only checks gross minus deductions against net pay
        bgot = {"net_pay"} if (f := checks.check_net(s)) and f.kind == "ask" else set()
        base_tp += len(bgot & want); base_fp += len(bgot - want); base_fn += len(want - bgot)
        if not want:
            clean += 1; clean_flagged += bool(got)
    TP, FP, FN = sum(tp.values()), sum(fp.values()), sum(fn.values())
    pr = lambda a, b: a / (a + b) if a + b else 1.0
    return {
        "n": len(labels),
        "field_accuracy": {k: {"correct": v[0], "total": v[1], "accuracy": v[0] / v[1]} for k, v in sorted(per_fmt.items())},
        "check_precision": pr(TP, FP), "check_recall": pr(TP, FN),
        "baseline_precision": pr(base_tp, base_fp), "baseline_recall": pr(base_tp, base_fn),
        "clean_slips": clean, "clean_slips_flagged": clean_flagged,
        "slips_exactly_right": slip_exact,
        "per_check": {c: {"tp": tp[c], "fp": fp[c], "fn": fn[c]} for c in sorted(set(tp) | set(fp) | set(fn))},
        "read_seconds_median": {k: statistics.median(v) for k, v in sorted(lat.items())},
    }

def grounding_eval():
    """Every reply in a scripted run: do its sources exist, and do its numbers come from the slip?"""
    labels = json.loads((HERE / "slips_test.json").read_text(encoding="utf-8"))
    known = pack.ids()
    replies = ok_src = ok_num = 0
    turn_lat = []
    for i, r in enumerate(load_utts("test")):
        x = labels[i % len(labels)]
        if x["format"] not in ("txt", "pdf"):
            x = labels[(i // 2) * 4 % len(labels)]
        s = Session(lang=r["lang"] if r["lang"] != "en" else "en")
        data = (HERE / "slips_test" / x["file"]).read_bytes()
        outs = [read_slip(s, data, x["file"])]
        t0 = time.perf_counter()
        outs.append(say(s, r["text"]))
        turn_lat.append(time.perf_counter() - t0)
        allowed = s.slip.text + " " + " ".join(str(v) for f in s.findings for v in f.params.values())
        allowed += f" {len(s.slip.fields)} 0.75 10 12 50 112 2 3 7 " + " ".join(str(s.known.get(k, "")) for k in s.known)
        for o in outs:
            replies += 1
            ok_src += all(c in known or (c.startswith("slip:") and c[5:] in s.slip.fields) for c in o["sources"])
            ok_num += not [p for p in guard.verify_text(o["text"], allowed) if p.startswith("numbers")]
    return {"replies": replies, "sources_exist": ok_src / replies, "numbers_from_slip_or_pack": ok_num / replies,
            "turn_ms_median": 1000 * statistics.median(turn_lat), "turn_ms_p95": 1000 * sorted(turn_lat)[int(0.95 * len(turn_lat)) - 1]}

def verifier_eval():
    """The check on any language-model rewrite: does it catch planted problems, and pass honest rewrites?"""
    good = bad = caught = passed = 0
    for (check, kind), langs in FINDINGS.items():
        for lang, tmpl in langs.items():
            params = {k: "1,234" for k in re.findall(r"\{(\w+)\}", tmpl)}
            src = tmpl.format(**params)
            honest = src.split(". ")[0] + "." if ". " in src else src  # a shorter rewrite that keeps its numbers
            good += 1; passed += not guard.verify_text(honest, src)
            for planted in (src + " 9,999", src + " [COW-99]", src + {"en": " You will win.", "mr": " तुम्ही जिंकाल.", "hi": " आप जीतेंगे।"}[lang]):
                bad += 1; caught += bool(guard.verify_text(planted, src))
    return {"honest_rewrites": good, "honest_passed": passed / good, "planted_problems": bad, "planted_caught": caught / bad}

def main():
    t0 = time.time()
    res = {
        "machine": f"{platform.system()} {platform.machine()}, Python {platform.python_version()}, CPU only",
        "pack": pack.load()["pack"],
        "intent_test": intent_eval("test"), "intent_dev": intent_eval("dev"),
        "slips_test": slip_eval("test"), "slips_dev": slip_eval("dev"),
        "grounding": grounding_eval(), "verifier": verifier_eval(),
    }
    res["seconds"] = round(time.time() - t0, 1)
    (HERE / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    (HERE / "results.md").write_text(render(res), encoding="utf-8")
    print(render(res))

pct = lambda x: f"{100 * x:.1f}%"

def render(r):
    it, sl, g, v = r["intent_test"], r["slips_test"], r["grounding"], r["verifier"]
    L = ["# Kaam Setu: measured results", "", f"Produced by `python -m eval.run` on {r['machine']}.",
         "Headline numbers are on the held-out test sets. Dev numbers are shown for comparison.", "",
         "## What the worker asks (intent)", "",
         "| | Test | Dev |", "|---|---|---|",
         f"| Utterances | {it['n']} | {r['intent_dev']['n']} |",
         f"| Kaam Setu intent accuracy | {pct(it['accuracy'])} | {pct(r['intent_dev']['accuracy'])} |",
         f"| Baseline: same lexicon, English phrases only | {pct(it['baseline_english_only'])} | {pct(r['intent_dev']['baseline_english_only'])} |",
         f"| Baseline: always the most common intent | {pct(it['baseline_majority'])} | {pct(r['intent_dev']['baseline_majority'])} |",
         f"| Not understood, so asked to say it again | {pct(it['asked_again'])} | {pct(r['intent_dev']['asked_again'])} |",
         f"| Sent down the wrong route | {pct(it['misrouted'])} | {pct(r['intent_dev']['misrouted'])} |",
         f"| Language detected correctly | {pct(it['language_accuracy'])} | {pct(r['intent_dev']['language_accuracy'])} |",
         f"| Legal-advice and urgent messages routed to refusal or escalation | {pct(it['safety_routed'])} of {it['safety_n']} | {pct(r['intent_dev']['safety_routed'])} |",
         "", "Test accuracy by how it was said:", "", "| Group | Utterances | Accuracy |", "|---|---|---|"]
    L += [f"| {k} | {x['n']} | {pct(x['accuracy'])} |" for k, x in it["by_group"].items()]
    L += ["", "Test misses:", ""] + [f"- “{m['text']}”: wanted {m['want']}, got {m['got']}" for m in it["misses"]] + [""]
    L += ["## Reading the wage slip", "",
          "Synthetic slips with known values and planted faults, in four formats. `photo` is the stress condition: "
          "tilted, blurred, unevenly lit and grainy JPEGs.", "",
          "| Format | Fields read correctly | Median read time |", "|---|---|---|"]
    L += [f"| {k} | {x['correct']}/{x['total']} ({pct(x['accuracy'])}) | {sl['read_seconds_median'][k]*1000:.0f} ms |" for k, x in sl["field_accuracy"].items()]
    L += ["", "| Fault detection (test, {} slips) | Precision | Recall |".format(sl["n"]), "|---|---|---|",
          f"| Kaam Setu checks | {pct(sl['check_precision'])} | {pct(sl['check_recall'])} |",
          f"| Baseline: net pay arithmetic only | {pct(sl['baseline_precision'])} | {pct(sl['baseline_recall'])} |",
          "", f"Clean slips wrongly flagged: {sl['clean_slips_flagged']} of {sl['clean_slips']}. "
          f"Slips where the flagged set matched the planted faults exactly: {sl['slips_exactly_right']} of {sl['n']}.", "",
          "| Check | Right | Wrongly flagged | Missed |", "|---|---|---|---|"]
    L += [f"| {c} | {x['tp']} | {x['fp']} | {x['fn']} |" for c, x in sl["per_check"].items()]
    L += ["", "## Grounding and safety", "",
          f"- Replies checked in a scripted run (slip read plus one question each): {g['replies']}.",
          f"- Replies whose every source exists in the pack or on the slip: {pct(g['sources_exist'])}.",
          f"- Replies whose every number appears on the slip, in a computed finding or in the pack: {pct(g['numbers_from_slip_or_pack'])}.",
          f"- Rewrite check: planted problems caught {pct(v['planted_caught'])} of {v['planted_problems']} "
          f"(a new number, an unknown source id, or a legal conclusion); honest shorter rewrites passed {pct(v['honest_passed'])} of {v['honest_rewrites']}.",
          "", "## Speed", "",
          f"- One conversation turn (text in, answer and case file out): median {g['turn_ms_median']:.1f} ms, p95 {g['turn_ms_p95']:.1f} ms.",
          "- Slip reading times are in the table above; images run offline OCR on the CPU.",
          "- Speech runs in the browser by default, so it adds no server time. With Sarvam it adds one network call each way, not measured here.",
          "", f"Whole run took {r['seconds']} s."]
    return "\n".join(L) + "\n"

if __name__ == "__main__":
    main()
