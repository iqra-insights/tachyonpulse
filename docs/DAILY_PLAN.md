# Daily plan: Day 1 = 20 Dec 2026 (updated for your dashboard)
Dashboard facts: MID = Weeks 1-2. Week 1 = 16-22 Dec, Week 2 = 23-29 Dec. Need **10 different commit days** (50+ changed characters each) + **2 write-ups**. You had 1/10 on 18 Dec.
From 20 Dec you have 10 days left (20-29 Dec) and need 9 of them. **You can miss at most ONE day.** Day 9 (28 Dec) = 10/10. 29 Dec is the spare day.
If you cannot manage this, tell your mentor TODAY (Raise Ticket or WhatsApp) and ask what happens to the Mid review.

| Day | Date | Task | Files | Commit message | Valid days after |
|---|---|---|---|---|---|
| 1 | 20 Dec | Clone repo, copy 5_PROJECT, 37 tests pass, push | all | feat: add TachyonPulse detector, EvidenceGraph, live ingest API and tests | 2/10 |
| 2 | 21 Dec | Run `py -0p` and `python -m profiling.sampling --help`; write what works/fails | docs/tachyon-findings.md | docs: record Tachyon availability on my machine | 3 |
| 3 | 22 Dec | Parser tests (3_DAILY_SNIPPETS Day 3). Then write the **Week 1 write-up** on the dashboard (Week 1 ends today) | tests/test_parser_extra.py | test: add parser edge cases | 4 |
| 4 | 23 Dec | Run overhead benchmark (5 repeats); write real numbers + Python/Windows version | docs/baseline.md | docs: add overhead results from my machine | 5 |
| 5 | 24 Dec | `python scripts/detection_proof.py`; write the result | docs/detection-proof.md | docs: add 50ms blocker detection results | 6 |
| 6 | 25 Dec | Run full system (README "Run"), screenshot, fix live-report link (Day 6 snippet) | docs/img/dashboard.png, App.tsx | fix(frontend): live source opens the live report | 7 |
| 7 | 26 Dec | Ignore framework frames + test (Day 7 snippet) | forensics/evidence_graph.py, tests/ | fix: ignore framework frames in EvidenceGraph | 8 |
| 8 | 27 Dec | Configurable weights + test (Day 8 snippet) | forensics/evidence_graph.py, tests/ | feat: configurable EvidenceGraph weights | 9 |
| 9 | 28 Dec | Weights experiment: 3 weight sets, same data, record rankings | docs/evidencegraph-experiments.md | docs: record weights experiment | **10 (MID eligible)** |
| 10 | 29 Dec | StallDetector threshold edge tests; write **Week 2 write-up** and save (last day of Week 2); demo script | tests/test_detector_thresholds.py, docs/demo-script.md | test: add detector threshold edge cases | 11 |
| 11 | 30 Dec | Mid-review notes; check Final tab dates | docs/mid-review-notes.md | docs: record mid-review feedback | |
| 12 | 31 Dec | Live stalls table (Day 14 snippet) | backend/main.py, App.tsx, tests/ | feat: show live stall durations | |
| 13 | 1 Jan | Hung-snapshot API (Day 15 snippet) | backend/main.py, tests/ | feat: expose hung-process snapshots | |
| 14 | 2 Jan | `docker build` + `docker run`; record exactly what happened | docs/deployment.md | docs: add deployment notes | |
| 15 | 3 Jan | README: real numbers, screenshot, limitations | README.md | docs: update README with measured results | |
| 16 | 4 Jan | Project report draft (docs/report-outline.md) | docs/report.md | docs: add project report draft | |
| 17 | 5 Jan | Week 3 write-up; PPT from docs/ppt-outline.md | docs/ | docs: add slides outline and week 3 notes | |
| 18 | 6 Jan | Viva notes, 8 questions in your own words | docs/viva-notes.md | docs: finalise viva notes | |
After Day 18: one real commit every day until the Final review dates shown in your dashboard. Week 4 write-up too.
Slipped day? Write one new test, or explain one file in docs/viva-notes.md, or fix a real bug. Never empty/duplicate commits, never fake dates.
Check: `python scripts/commit_days.py --since 2026-12-16 --until 2026-12-29` (approximation; dashboard wins).
Ask mentor once: where to submit report/PPT/video; social-media-video format; must AI-written starter code be disclosed.
