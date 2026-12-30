# Start here — Windows Command Prompt

## First: preserve existing Git history
Keep this ZIP as a backup. Do not delete the old folder, use git init, make a new GitHub repository, or force push. Right-click the ZIP and choose Extract All. Set the extraction destination to `%USERPROFILE%\Downloads\TachyonPulse_Complete` so that the extracted folder contains `tachyonpulse` and `START_HERE.md`.

Open Command Prompt (or VS Code terminal set to Command Prompt, not PowerShell).

    cd /d "%USERPROFILE%\Downloads"
    git clone https://github.com/iqra-insights/tachyonpulse.git tachyonpulse-final
    cd tachyonpulse-final
    git status --short --branch

If folder tachyonpulse-final already exists, choose a fresh suffix e.g. tachyonpulse-final-2 and use it throughout. If git clone fails, fix login/network first. Never copy over a folder holding uncommitted files without backing it up.

Copy the extracted source into the fresh clone. Adjust the source path if you extracted elsewhere.

    robocopy "%USERPROFILE%\Downloads\TachyonPulse_Complete\tachyonpulse" "%USERPROFILE%\Downloads\tachyonpulse-final" /E /XD .git .venv node_modules __pycache__ .pytest_cache dist /XF *.db *.pyc .env

Robocopy exit codes 0–7 are normally successful; 8+ indicates a copy error. It does not delete destination files (no /MIR). Inspect differences:

    git status --short
    git diff --stat
    git diff -- tests/test_parser_extra.py

If the original parser file differs from the copy, preserve your GitHub version if equivalent using `git restore tests/test_parser_extra.py` (only after reviewing its diff; don't discard your uncommitted personal changes).

## Setup and verify
    python --version
    python -m venv .venv
    .venv\Scripts\activate.bat
    python -m pip install -r requirements.txt
    python -m pytest -q

Reference result is 55 passing tests, but run on your Windows system. Don't push if tests fail; share the exact output. Timing tests can be noisy. Keep the venv inside the fresh clone.

    python scripts\detection_proof.py
    python scripts\weights_experiment.py
    python scripts\live_proof.py
    python scripts\overhead_compare.py --repeats 5 -n 1000 -c 20

Windows results belong in separate files. Edit baseline/detection docs with an honest Windows section, not by overwriting Linux values or claiming the results before running. The benchmark may take several minutes. It writes reports\overhead.json (gitignored).

## Open the dashboard
    python -m uvicorn backend.main:app --port 9000

Open http://127.0.0.1:9000/ in Edge or Chrome. Demo mode needs only the backend. For live mode, use two more Command Prompt terminals and activate venv in both:

    cd /d "%USERPROFILE%\Downloads\tachyonpulse-final"
    .venv\Scripts\activate.bat

Terminal 2:
    set TP_MONITOR=1
    python -m uvicorn simulator.app:app --port 8000

Terminal 3:
    curl.exe "http://127.0.0.1:8000/blocking?ms=70"
    curl.exe "http://127.0.0.1:8000/blocking?ms=70"
    curl.exe "http://127.0.0.1:8000/blocking?ms=70"
    python scripts\feed_backend.py

Dashboard > Live > Refresh data. Save your own screenshot as docs\img\dashboard-windows.png. Stop servers with Ctrl+C.

## Commit after review
Read the code, run verification, log actual personal work and disclose assistance according to mentor guidance.

    git status --short
    git diff --stat
    git add .
    git diff --cached --stat
    git commit -m "feat: integrate verified runtime forensics improvements"
    git push origin main
    git status --short --branch

Do not push .venv, node_modules, database, credentials or private stack traces. Check GitHub Actions and Infotact's Commits tab. Check Final tab for dates and Handbook for write-up, report, PPT and video submission. Never backdate. A single push affects one commit day at most.
