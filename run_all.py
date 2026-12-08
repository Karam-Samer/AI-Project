import os
import subprocess
import sys
import time

folder = os.path.dirname(os.path.abspath(__file__))

DEFAULTS = [(4, 20, 5), (6, 20, 10), (9, 10, 10)]


def ask_number(prompt, default, is_float=False):
    raw = input(prompt).strip()
    if not raw:
        return str(default)
    val = float(raw) if is_float else int(raw)
    if val <= 0:
        raise ValueError("Must be greater than 0")
    return str(val)


if len(sys.argv) == 7:
    bench_args = sys.argv[1:]
else:
    bench_args = []
    for size, def_runs, def_time in DEFAULTS:
        try:
            runs = ask_number(f"{size}x{size} number of runs (Enter for {def_runs}): ", def_runs)
            limit = ask_number(f"{size}x{size} time limit in seconds (Enter for {def_time}): ", def_time, is_float=True)
        except ValueError:
            sys.exit("Runs must be a positive integer and time limit must be a positive number.")
        bench_args.extend([runs, limit])

steps = [
    ("Tests", [sys.executable, "-m", "pytest", "tests", "-q", "-rs"]),
    ("Benchmark", [sys.executable, "-m", "evaluation.benchmark", *bench_args]),
]

summary = []
for title, command in steps:
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60, flush=True)
    start = time.time()
    code = subprocess.run(command, cwd=folder).returncode
    summary.append((title, code, time.time() - start))

print("\n" + "=" * 60)
print("SUMMARY")
print("=" * 60)
for title, code, seconds in summary:
    print(f"{title:15} {'PASS' if code == 0 else 'FAIL'}   {seconds:.1f}s")

sys.exit(1 if any(code for _, code, _ in summary) else 0)
