> Historical starter material. The current upgrade, dates, and verification are in README.md, docs/WINDOWS_START_HERE.md and docs/DAILY_PLAN.md. Do not rely on older planned dates or test counts.

# TachyonPulse: complete guide (Iqra Siddiqui, Group 28)

## 1. What you have
- `tachyonpulse/` project (this zip): detector, EvidenceGraph, live-ingest API, SQLite, React dashboard, 37 tests, CI, Dockerfile.
- docs/DAILY_PLAN.md (what to do each day), docs/DAILY_SNIPPETS.md (tested code for the code days), docs/templates/ (blank forms for findings/baseline/proof/experiments/write-ups/viva), docs/design-decisions.md (viva), docs/PORTFOLIO.md (resume/LinkedIn, only after real results).

## 2. Why the plan looks like this (from your dashboard)
Mid review needs 10 different commit days in Weeks 1-2 (16-29 Dec), each commit 50+ changed characters, plus 2 weekly write-ups. You had 1. From 20 Dec the plan reaches 10 on 28 Dec; 29 Dec is the only spare day.

## 3. Day 1 commands (PowerShell, in VS Code terminal)
```
cd $HOME\Documents
git clone https://github.com/iqra-insights/tachyonpulse.git
```
Unzip, copy everything inside the `tachyonpulse` folder of the zip into the cloned folder (replace README.md/.gitignore; never copy .venv or node_modules).
```
cd tachyonpulse
python -m venv .venv
.\.venv\Scripts\Activate.ps1        # blocked? Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements.txt
python -m pytest -q                 # expect 37 passed
git add .
git commit -m "feat: add TachyonPulse detector, EvidenceGraph, live ingest API and tests"
git push
```
Check the repo on GitHub, then the dashboard Commits tab (refresh) shows 2/10.

## 4. Every day
`.\.venv\Scripts\Activate.ps1` -> `git status` -> do the day's task -> `python -m pytest -q` -> `git diff --stat` -> `git add <files>` -> `git commit -m "<message from plan>"` -> `git push` -> check GitHub + dashboard -> add a dated line to docs/individual-contribution.md.
Fill docs from docs/templates/ with YOUR real results only (copy the template, remove "-template" from the name). An empty template is not work and may not reach 50 characters.

## 5. Run the whole system (Day 6)
See README "Run". Three terminals: simulator with `$env:TP_MONITOR="1"`, backend, then curl `/blocking?ms=70` a few times and `python scripts\feed_backend.py`. Open http://127.0.0.1:9000/app/ and choose source "live".

## 6. Reviews
Mid: save write-ups first, join on time (attendance 5), demo: /blocking -> stall -> flamegraph -> EvidenceGraph ranking -> report; state limitations honestly. Viva (5): explain detector, ranking signals, ingest/security, limits. Social-media video (5): ask the mentor for the format.
Score: 70 per month, minimum 45/70 for stipend (up to Rs 5,000). No guarantee.

## 7. Limitations to say out loud
Detector is in-process (not external PID attach). Tachyon needs Python 3.15 and is unverified until Day 2. EvidenceGraph weights are heuristic. Overhead must be measured by you. Docker/deployment untested until Day 16.
