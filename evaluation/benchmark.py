import csv
import os
import random
import struct
import sys
import zlib
import requests
from huggingface_hub import list_repo_files
from main import ALGORITHMS, solve
from evaluation.metrics import summarize, format_table, format_failures

REPO_ID = "certen/Sudoku-1M-Puzzles"
KAGGLE_4X4_URL = "https://www.kaggle.com/api/v1/datasets/download/redraiment/complete-13-million-4x4-sudoku-puzzles"
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE_PATHS = {
    4: os.path.join(ROOT_DIR, "data", "sudoku_4x4.csv"),
    6: os.path.join(ROOT_DIR, "data", "sudoku_6x6.csv"),
    9: os.path.join(ROOT_DIR, "data", "sudoku_sample.csv"),
}


def download_sample(path=SAMPLE_PATHS[9], rows=2000):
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


def download_4x4(path=SAMPLE_PATHS[4], rows=2000):
    resp = requests.get(KAGGLE_4X4_URL, stream=True, timeout=30)
    resp.raise_for_status()
    chunks = resp.iter_content(chunk_size=65536)
    buf = next(chunks)
    fn_len, ex_len = struct.unpack("<HH", buf[26:30])
    decomp = zlib.decompressobj(-zlib.MAX_WBITS)
    text = decomp.decompress(buf[30 + fn_len + ex_len:]).decode("utf-8", errors="ignore")
    sampled = []
    for i in range(100):
        try:
            text += decomp.decompress(next(chunks)).decode("utf-8", errors="ignore")
        except StopIteration:
            break
        if i >= 15:
            lines = text.splitlines()
            text = lines[-1] if lines and not text.endswith("\n") else ""
            valid = [l.strip() for l in lines[:-1] if len(l.strip()) == 33 and "," in l]
            if valid:
                step = max(1, len(valid) // 25)
                sampled.extend(valid[::step][:25])
        else:
            last_nl = text.rfind("\n")
            if last_nl != -1:
                text = text[last_nl + 1:]
        if len(sampled) >= rows:
            break
    resp.close()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("puzzle,solution\n" + "\n".join(sampled[:rows]) + "\n")


def prepare_6x6(path=SAMPLE_PATHS[6], rows=1500):
    source = os.path.join(os.path.expanduser("~"), "Desktop", "sudoku_6x6.csv")
    if not os.path.exists(source):
        raise FileNotFoundError(f"Missing 6x6 dataset: {source}")
    groups = {"easy": [], "medium": [], "hard": []}
    with open(source, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            groups.setdefault(row.get("difficulty", "easy"), []).append(f"{row['puzzle']},{row['solution']}")
    kept = []
    idx = 0
    while len(kept) < rows:
        added = False
        for key in groups:
            if idx < len(groups[key]):
                kept.append(groups[key][idx])
                added = True
                if len(kept) >= rows:
                    break
        if not added:
            break
        idx += 1
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("puzzle,solution\n" + "\n".join(kept) + "\n")


def parse_board(text, size=9):
    return [[int(text[r * size + c]) for c in range(size)] for r in range(size)]


def load_puzzles(n=20, size=9, shuffle=False):
    path = SAMPLE_PATHS[size]
    if not os.path.exists(path):
        if size == 4:
            download_4x4(path, max(2000, n))
        elif size == 6:
            prepare_6x6(path, max(1500, n))
        else:
            download_sample(path, max(2000, n))
    with open(path, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if len(rows) < n and size == 9:
        download_sample(path, max(2000, n))
        return load_puzzles(n, size=size, shuffle=shuffle)
    chosen = random.SystemRandom().sample(rows, min(n, len(rows))) if shuffle else rows[:n]
    return [(parse_board(row["puzzle"], size), parse_board(row["solution"], size)) for row in chosen]


def run_benchmark(names, n=10, time_limit=10, size=9):
    puzzles = load_puzzles(n, size=size, shuffle=True)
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


def main():
    configs = [(4, 10, 5.0), (6, 10, 10.0), (9, 5, 10.0)]
    if __name__ == "__main__":
        if len(sys.argv) == 7:
            configs = [
                (4, int(sys.argv[1]), float(sys.argv[2])),
                (6, int(sys.argv[3]), float(sys.argv[4])),
                (9, int(sys.argv[5]), float(sys.argv[6])),
            ]
        elif len(sys.argv) in (2, 3):
            n = int(sys.argv[1])
            t = float(sys.argv[2]) if len(sys.argv) == 3 else 10.0
            configs = [(4, n, t), (6, n, t), (9, n, t)]
    for size, n, time_limit in configs:
        print(f"\n=== {size}x{size} (runs={n}, time_limit={time_limit}s) ===")
        summaries = run_benchmark(list(ALGORITHMS.keys()), n=n, time_limit=time_limit, size=size)
        print(format_table(summaries))
        failures = format_failures(summaries)
        if failures:
            print(failures)


if __name__ == "__main__":
    main()
