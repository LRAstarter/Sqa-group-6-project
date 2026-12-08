# Phase 6: FrontEnd A and Python backend

This package integrates the supplied FrontEnd A. It includes its search and
admin account listing features, the Python backend, Bash daily and weekly
scripts, independent expected states, tests, and actual run evidence.

## Run on Linux or Windows with WSL

Open a Bash terminal in this extracted folder. Requirements: Bash, a C++17
compiler (g++), Python 3.10 or later, and pytest for tests. On Windows use WSL
with those programs installed inside WSL. The Bash scripts were tested on Linux;
no native Windows batch implementation is claimed.

```bash
python3 -m pip install -r requirements.txt
bash scripts/build.sh
bash scripts/daily.sh scenarios/initial scenarios/week/day1 runs/day_demo
bash scripts/weekly.sh scenarios/initial scenarios/week runs/week_demo
bash scripts/test.sh
```

Use a new output directory on every run. Existing output directories are refused.
Optional environment settings: CXX for the compiler and PYTHON for the interpreter.
The scripts resolve their own project root, and quote paths containing spaces.

Frontend alone (transaction output is appended at each logout, so use a new path):

```bash
./build/frontend scenarios/initial/users.txt scenarios/initial/games.txt scenarios/initial/collection.txt my_daily.txt < scenarios/week/day1/01_admin.txt
```

For an interactive session omit the input redirection. Type `login`, the username,
commands and prompted values, then `logout`. End input with Ctrl+D on Linux.

Backend alone, after a daily run has produced merged.txt:

```bash
python3 Backend.py --users runs/day_demo/old/users.txt --games runs/day_demo/old/games.txt --collection runs/day_demo/old/collection.txt --transactions runs/day_demo/merged.txt --output runs/backend_demo
```

## Data flow

Each daily invocation copies all three initial state files into old/. Every
frontend process reads this same snapshot. Session inputs are sorted by filename;
number prefixes make the order explicit. Each session has its own daily text and
console file. The script concatenates the daily files unchanged, retaining every
00 record. The backend processes the entire merged file and writes new/users.txt,
new/games.txt and new/collection.txt. A COMPLETE marker indicates success.

weekly.sh invokes daily.sh five times. Day N+1 receives all three new state files
from day N. Frontend and backend remain separate processes with file-only exchange.
A failed day stops the week. A failed validation never publishes new state.
A write failure may leave an incomplete directory without COMPLETE; preserve it
for diagnosis and rerun into a fresh directory after fixing the problem.

## Evidence

- evidence/week/day1/inputs and merged.txt: required example daily run.
- evidence/week/day1 through day5/new: all 15 required resulting state files.
- evidence/week/dayN/sessions: individual transaction files and terminal logs.
- evidence/frontend_final: 147 supplied FrontEnd A test results and transcripts.
- evidence/pytest_results.xml and final_tests.txt: final backend/integration results.
- tests/expected_week: independently calculated expected state for every day.
- evidence/baseline_integration.json and baseline_frontend_a.json: observed defects.
- evidence/source_changes.diff: exact code differences from the supplied sources.

The old frontend's exact transcript suite is not used as an oracle for FrontEnd A.
The selected frontend's own 147 expectations are retained. Backend Phase 5 model
tests are retained; obsolete parser tests targeting underscores/digit-only money
are replaced by integration tests for the selected frontend's interface.

## Submission

Repository root:

```bash
git add Phase6
git diff --cached --stat
git commit -m "Complete Phase 6 frontend and backend integration"
git pull --rebase
git push
```
