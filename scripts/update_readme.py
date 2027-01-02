"""Rebuild the progress numbers in README.md from the solution files."""
import os, re, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))
FOLDERS = ["arrays-hashing", "two-pointers", "stacks-linked-lists", "binary-search",
           "trees", "recursion-backtracking", "graphs", "dynamic-programming", "mock-rounds"]

def first_commit_date(path):
    out = subprocess.run(
        ["git", "log", "--follow", "--diff-filter=A", "--date=format-local:%Y-%m-%d",
         "--format=%ad", "--", str(path)],
        capture_output=True, text=True, check=True,
        env={**os.environ, "TZ": "Asia/Kolkata"}).stdout.split()
    return out[-1] if out else datetime.now(IST).strftime("%Y-%m-%d")

EXTENSIONS = {".py", ".cpp", ".java", ".js", ".ts", ".c", ".go", ".rs", ".kt", ".cs", ".rb", ".swift"}
IGNORE_DIRS = {".git", ".github", "scripts"}

def slug(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return re.sub(r"^\d+-", "", s)

# 1. Find solutions: scan whole repo (supports topic folders and LeetSync folders)
solved, mocks = {}, 0
for f in Path(".").rglob("*"):
    if not f.is_file() or f.suffix.lower() not in EXTENSIONS:
        continue
    if any(part in IGNORE_DIRS or part.startswith(".") for part in f.parts[:-1]):
        continue
    content = f.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"leetcode\.com/problems/([a-z0-9-]+)", content)
    if m:
        key = m.group(1)
    elif f.stem.lower() in {"solution", "main"} and f.parent != Path("."):
        key = slug(f.parent.name)
    else:
        key = slug(f.stem)
    date = first_commit_date(f)
    solved[key] = min(date, solved.get(key, date))
    mocks += "mock-rounds" in f.parts

# 2. Fill the Date Solved column and count per topic
topic_folder = {"Arrays & Hashing": 0, "Two Pointers": 1, "Sliding Window": 1, "Stacks": 2,
                "Linked Lists": 2, "Binary Search": 3, "Sorting": 3, "Trees": 4,
                "Backtracking": 5, "Graphs": 6, "Dynamic Programming": 7}
done, total, dates, matched = [0] * 8, [0] * 8, [], set()
lines = Path("README.md").read_text(encoding="utf-8").split("\n")
for i, line in enumerate(lines):
    link = re.search(r"\[Link\]\(https://leetcode\.com/problems/([a-z0-9-]+)", line)
    if not link:
        continue
    cells = line.split("|")
    t = topic_folder.get(cells[4].strip())
    if t is not None:
        total[t] += 1
    date = solved.get(link.group(1))
    if date:
        if t is not None:
            done[t] += 1
        dates.append(date)
        matched.add(link.group(1))
    cells[5] = f" {date or '—'} "
    lines[i] = "|".join(cells)
text = "\n".join(lines)

# 3. Topic table
for n, folder in enumerate(FOLDERS):
    count = f"{done[n]} / {total[n]}" if n < 8 else f"{mocks} / 5"
    text = re.sub(rf"\d+ / \d+( \| \[{folder}/\])", rf"{count}\g<1>", text)

# 4. Badges: total solved and current streak
days = set(solved.values())
day = datetime.now(IST).date()
if day.isoformat() not in days:
    day -= timedelta(days=1)  # streak is still alive until today ends
streak = 0
while day.isoformat() in days:
    streak, day = streak + 1, day - timedelta(days=1)
text = re.sub(r"Problems%20Solved-\d+", f"Problems%20Solved-{len(dates) + mocks}", text)
text = re.sub(r"Current%20Streak-\d+", f"Current%20Streak-{streak}", text)

Path("README.md").write_text(text, encoding="utf-8")
for key in sorted(set(solved) - matched):
    print(f"Not in tracker: {key}")
