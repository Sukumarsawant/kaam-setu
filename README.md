<p align="center"><img src="docs/logo.svg" width="128" alt="Kaam Setu logo"></p>

<h1 align="center">Kaam Setu</h1>

<p align="center"><em>Your wage slip, explained in your own language.</em></p>

<p align="center"><a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue.svg"></a></p>

**A voice-first helper for a worker in India who has a problem with wages or PF. Marathi first, Hindi second, English too.**

The worker speaks or types. Kaam Setu reads their wage slip (a phone photo, a PDF or text), says in plain language what it shows, checks it for the common problems, answers questions about it, and builds a case file: what they already have, what is missing, where to go, and a draft letter or complaint they can change and send themselves.

It never states legal advice as fact. Every rule it mentions is a quote from a short, sourced information pack, shown with the authority it comes from. Questions like "will I win?" are refused, and the worker is pointed to the authority that decides.

![Slip photo read in Marathi](docs/screenshots/01_slip_photo_read.png)

## Run it

```bash
docker compose up --build
```

Open http://localhost:8000. Nothing else is needed: no key, no account, no internet at run time. The Docker build runs the test suite and fails if a test fails.

Without Docker (Python 3.11 or newer):

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
pip install --no-deps -r requirements-ocr.txt   # offline OCR for slip photos
uvicorn kaamsetu.api:app --port 8000
```

Tests and measurements:

```bash
pip install -r requirements-dev.txt
python -m pytest -q          # 29 tests
python -m eval.run           # writes eval/results.md and eval/results.json
```

Optional keys go in `.env` (see `.env.example`). With `SARVAM_API_KEY`, speech in and out goes through Sarvam AI's Marathi and Hindi models on the server. With `LLM_API_KEY`, a language model rewrites checked answers in simpler words, and its output is accepted only if it passes the same grounding check (below); otherwise the original answer is used.

## What it does, step by step

1. **Listen.** Speech in comes from the browser (`mr-IN`, `hi-IN`, `en-IN`) or from Sarvam on the server. The worker can type instead. The 🔊 button reads any answer aloud.
2. **Read the slip.** `kaamsetu/payslip.py` reads labelled lines in English, Marathi and Hindi from text, PDF or an image (RapidOCR, on the CPU, offline). It repairs common OCR slips such as `ES1` for `ESI` or `7.,750` for `7,750`.
3. **Check the slip.** `kaamsetu/checks.py` runs nine fixed checks on the printed numbers only: net pay, earnings sum, deductions sum, deductions over 50%, pay date after the 7th of the next month, PF rate, PF on basic only, ESI rate and a missing UAN. Each finding cites the pack entry it rests on.
4. **Understand the question.** `kaamsetu/intents.py` maps what was said to one of eight intents, detects the language (including Marathi or Hindi written in Latin letters) and picks up the month and amount.
5. **Build the case file.** `kaamsetu/casefile.py` has four routes: late wages, short wages or wrong deductions, final settlement, and PF not credited. Each route says what facts and documents are needed, asks for what is missing one item at a time, names the authority and drafts the letter or complaint text.
6. **Guard every reply.** `kaamsetu/guard.py` refuses legal verdicts, escalates urgent cases to 112 and blocks any rewritten answer that adds a number, a source or a legal conclusion that was not already there.

```mermaid
flowchart LR
  V[Voice or text] --> STT[Speech to text<br/>browser or Sarvam]
  STT --> I[Intent, language<br/>and slots]
  P[Slip: photo, PDF, text] --> R[Slip reader<br/>RapidOCR offline]
  R --> C[9 fixed checks]
  PK[(Information pack<br/>8 sourced quotes)] --> C
  I --> D[Dialog]
  C --> D
  D --> G{Guard}
  G -- legal verdict --> REF[Refuse and name<br/>the authority]
  G -- urgent --> ESC[Escalate: 112<br/>or labour office]
  G -- ok --> CF[Case file:<br/>facts, documents,<br/>steps, draft]
  CF --> LLM[Optional LLM<br/>simpler words]
  LLM --> VER{Grounding<br/>check}
  VER -- passes --> OUT[Answer + source chips<br/>+ speech out]
  VER -- fails --> OUT2[Original answer]
```

## Where it stops

Kaam Setu prepares. The worker acts.

| Kaam Setu does | Kaam Setu never does |
|---|---|
| Read the slip and say what it shows | Send, file or submit anything |
| Point out numbers that do not add up, with the arithmetic | Say that the employer broke the law |
| Quote the rule and name who issued it | Say what a court or authority will decide |
| List missing documents and the next step | Ask for Aadhaar, bank or password details |
| Draft a letter or complaint the worker edits | Keep the slip after the session ends |

Sessions are in memory only and end after 30 minutes. Slips are read and not stored.

## Measured results

All numbers below come from `python -m eval.run` and are in `eval/results.md`. Intent and slip numbers are on held-out test sets that were written separately from the dev sets used while building.

**What the worker asks (79 test utterances in Marathi, Hindi, English and romanised speech)**

| | Kaam Setu | English-only baseline | Majority baseline |
|---|---|---|---|
| Intent accuracy | 60.8% | 20.3% | 19.0% |
| Sent down the wrong route | 6.3% | | |
| Not understood, asked again | 32.9% | | |
| Language detected correctly | 92.4% | | |
| Legal and urgent messages caught (14) | 78.6% | | |

**Reading and checking the slip (80 synthetic test slips)**

| Format | Fields read correctly | Median read time |
|---|---|---|
| PDF | 264/264 (100%) | 4 ms |
| Phone photo (tilted, blurred, grainy) | 251/252 (99.6%) | about 0.45 s |
| PNG | 259/260 (99.6%) | about 0.49 s |
| Text | 255/255 (100%) | 3 ms |

| Fault detection | Precision | Recall |
|---|---|---|
| Kaam Setu, 9 checks | 97.8% | 98.9% |
| Baseline: net pay arithmetic only | 100% | 5.6% |

Clean slips wrongly flagged: 0 of 20.

**Grounding and speed**

- 158 scripted replies: every cited source exists, and every number is on the slip, in a computed finding or in the pack (100%).
- Rewrite check: 162 of 162 planted problems caught (a new number, an unknown source or a legal conclusion); 54 of 54 honest shorter rewrites passed.
- One conversation turn takes about 1 ms on the server. Speech in the browser adds no server time.

**One honest note on the test set.** The ESI check first used the printed gross pay. On the test set that caused false alarms whenever gross itself was wrong, so I changed it to use the sum of the earnings lines when the two differ. That change was made after seeing test results, so the ESI row is not a clean held-out number.

## Limits

- **Understanding speech is the weak part.** A third of unseen test sentences were not understood, mostly new ways of saying "my salary is late" such as "seth ne paise nahi diye". The safe failure is to ask again, not to guess, and every "not understood" reply says to call 112 if someone is in danger. Two urgent test messages (a confiscated Aadhaar card and a child working on site) were not caught.
- The slips are synthetic. Real slips from more employers would lower the reading numbers.
- Marathi and Hindi wording needs review by native speakers.
- The information pack is a sample for Maharashtra. Its quotes and links were checked when it was written (see `retrieved` in `kaamsetu/pack/sources.json`) and should be checked again before any real use, including the current EPF wage ceiling.
- The Sarvam speech adapter follows Sarvam's published API but was not tested against the live service. The optional language model was not measured.

## Files

| Path | What it is |
|---|---|
| `kaamsetu/` | The app: slip reader, checks, intents, dialog, case file, guard, API |
| `kaamsetu/pack/sources.json` | The information pack: 8 quotes, each with authority, link and summaries in 3 languages |
| `web/` | The single-page app, with Noto Sans Devanagari served locally |
| `eval/` | Test sets, the slip generator and the measurement script |
| `tests/` | 29 tests |
| `docs/DEMO.md` | Script for the demo video |
| `docs/screenshots/` | Screenshots, taken by `docs/demo/shoot.mjs` from the running app |

## Licence

MIT. Noto Sans Devanagari is under the SIL Open Font License (`web/fonts/OFL.txt`).
