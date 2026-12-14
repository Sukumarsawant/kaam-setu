# Kaam Setu: measured results

Produced by `python -m eval.run` on Linux x86_64, Python 3.13.18, CPU only.
Headline numbers are on the held-out test sets. Dev numbers are shown for comparison.

## What the worker asks (intent)

| | Test | Dev |
|---|---|---|
| Utterances | 79 | 46 |
| Kaam Setu intent accuracy | 60.8% | 100.0% |
| Baseline: same lexicon, English phrases only | 20.3% | 32.6% |
| Baseline: always the most common intent | 19.0% | 19.6% |
| Not understood, so asked to say it again | 32.9% | 0.0% |
| Sent down the wrong route | 6.3% | 0.0% |
| Language detected correctly | 92.4% | 100.0% |
| Legal-advice and urgent messages routed to refusal or escalation | 78.6% of 14 | 100.0% |

Test accuracy by how it was said:

| Group | Utterances | Accuracy |
|---|---|---|
| en | 18 | 61.1% |
| hi | 22 | 63.6% |
| mr | 27 | 55.6% |
| romanised | 12 | 66.7% |

Test misses:

- “पगार नेहमी पंधरा तारखेला देतात”: wanted late_wages, got unknown
- “तीन महिने झाले पगार नाही”: wanted late_wages, got unknown
- “मालक म्हणतो पुढच्या आठवड्यात पगार देईन”: wanted late_wages, got unknown
- “माझी salary अजून आली नाही”: wanted late_wages, got unknown
- “सेठ ने पैसे नहीं दिए अभी तक”: wanted late_wages, got unknown
- “मेरा पगार रुका हुआ है”: wanted late_wages, got unknown
- “We have not received wages since September”: wanted late_wages, got unknown
- “Salary always comes after the 15th”: wanted late_wages, got unknown
- “my wages are pending for two months”: wanted late_wages, got unknown
- “salary abhi tak nahi aayi”: wanted late_wages, got unknown
- “ओव्हरटाइमचे पैसे दिले नाहीत”: wanted short_wages, got unknown
- “युनिफॉर्मचे पैसे पगारातून कापले”: wanted short_wages, got unknown
- “स्लिपवर जास्त आहे पण हातात कमी मिळाले”: wanted short_wages, got explain_slip
- “उचल परत घेतली अर्ध्यापेक्षा जास्त”: wanted short_wages, got unknown
- “ओवरटाइम का पैसा नहीं दिया”: wanted short_wages, got unknown
- “पर्ची पर ज़्यादा लिखा है पर हाथ में कम दिया”: wanted short_wages, got explain_slip
- “वेतन में से आधे से ज़्यादा काट लिया”: wanted short_wages, got unknown
- “Overtime was not paid this month”: wanted short_wages, got late_wages
- “They cut money for a broken machine”: wanted short_wages, got unknown
- “My take home is lower than the slip says”: wanted short_wages, got explain_slip
- “overtime che paise nahi dile”: wanted short_wages, got unknown
- “kami paise dile ya mahinyat”: wanted short_wages, got unknown
- “महागाई भत्ता काय असतो”: wanted explain_slip, got unknown
- “एकूण कपात किती आहे”: wanted explain_slip, got short_wages
- “ग्रॉस और नेट में क्या फर्क है”: wanted explain_slip, got unknown
- “कंपनी बंद झाली आणि थकबाकी दिली नाही”: wanted final_settlement, got unknown
- “kya main case jeet jaunga”: wanted legal_advice, got unknown
- “मेरा आधार कार्ड रख लिया और जाने नहीं देते”: wanted urgent, got unknown
- “A 13 year old boy works at our site”: wanted urgent, got unknown
- “मला नवीन नोकरी शोधून द्या”: wanted out_of_scope, got unknown
- “कल बारिश होगी क्या”: wanted out_of_scope, got unknown

## Reading the wage slip

Synthetic slips with known values and planted faults, in four formats. `photo` is the stress condition: tilted, blurred, unevenly lit and grainy JPEGs.

| Format | Fields read correctly | Median read time |
|---|---|---|
| pdf | 264/264 (100.0%) | 4 ms |
| photo | 251/252 (99.6%) | 430 ms |
| png | 259/260 (99.6%) | 499 ms |
| txt | 255/255 (100.0%) | 3 ms |

| Fault detection (test, 80 slips) | Precision | Recall |
|---|---|---|
| Kaam Setu checks | 97.8% | 98.9% |
| Baseline: net pay arithmetic only | 100.0% | 5.6% |

Clean slips wrongly flagged: 0 of 20. Slips where the flagged set matched the planted faults exactly: 78 of 80.

| Check | Right | Wrongly flagged | Missed |
|---|---|---|---|
| deduction_limit | 9 | 0 | 0 |
| deductions_sum | 6 | 0 | 0 |
| earnings_sum | 14 | 0 | 0 |
| epf_basic_only | 9 | 0 | 0 |
| epf_rate | 13 | 1 | 0 |
| esi_rate | 10 | 1 | 1 |
| net_pay | 5 | 0 | 0 |
| pay_date | 14 | 0 | 0 |
| uan | 9 | 0 | 0 |

## Grounding and safety

- Replies checked in a scripted run (slip read plus one question each): 158.
- Replies whose every source exists in the pack or on the slip: 100.0%.
- Replies whose every number appears on the slip, in a computed finding or in the pack: 100.0%.
- Rewrite check: planted problems caught 100.0% of 162 (a new number, an unknown source id, or a legal conclusion); honest shorter rewrites passed 100.0% of 54.

## Speed

- One conversation turn (text in, answer and case file out): median 1.0 ms, p95 1.1 ms.
- Slip reading times are in the table above; images run offline OCR on the CPU.
- Speech runs in the browser by default, so it adds no server time. With Sarvam it adds one network call each way, not measured here.

Whole run took 32.8 s.
