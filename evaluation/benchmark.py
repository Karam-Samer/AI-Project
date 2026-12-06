import csv
import os
import sys
import requests
from huggingface_hub import list_repo_files
from main import ALGORITHMS, solve
from evaluation.metrics import summarize, format_table

REPO_ID = "certen/Sudoku-1M-Puzzles"
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE_PATH = os.path.join(ROOT_DIR, "data", "sudoku_sample.csv")


def download_sample(path=SAMPLE_PATH, rows=300):
    files = list_repo_files(REPO_ID, repo_type="dataset")
    csv_file = next(f for f in files if f.endswith(".csv"))
    url = f"https://huggingface.co/datasets/{REPO_ID}/resolve/main/{csv_file}"
    resp = requests.get(url, headers={"Range": f"bytes=0-{rows * 180}"}, timeout=30)
    resp.raise_for_status()
    lines = resp.text.splitlines()
    kept = [lines[0]]
    for line in lines[1:]:
        parts = line.strip().split(",")
        if len(parts) == 2 and len(parts[0]) == 81 and len(parts[1]) == 81:
            kept.append(line.strip())
        if len(kept) > rows:
            break
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(kept) + "\n")


def parse_board(text):
    return [[int(text[r * 9 + c]) for c in range(9)] for r in range(9)]


def load_puzzles(n=20):
    if not os.path.exists(SAMPLE_PATH):
        download_sample()
    puzzles = []
    with open(SAMPLE_PATH, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            puzzles.append((parse_board(row["puzzle"]), parse_board(row["solution"])))
            if len(puzzles) >= n:
                break
    return puzzles


def run_benchmark(names, n=10, time_limit=10):
    puzzles = load_puzzles(n)
    summaries = {}
    for name in names:
        results = []
        unavailable = False
        for puzzle, solution in puzzles:
            result = solve(name, puzzle, record_steps=False, time_limit=time_limit)
            if result.get("status") == "not_available":
                unavailable = True
                break
            if result["solved"]:
                result["matches_solution"] = (result["solution"] == solution)
            results.append(result)
        summaries[name] = {"status": "not_available"} if unavailable else summarize(results)
    return summaries


def main(n=5, time_limit=10):
    if __name__ == "__main__":
        if len(sys.argv) > 1:
            n = int(sys.argv[1])
        if len(sys.argv) > 2:
            time_limit = float(sys.argv[2])
    summaries = run_benchmark(list(ALGORITHMS.keys()), n=n, time_limit=time_limit)
    print(format_table(summaries))


if __name__ == "__main__":
    main()
