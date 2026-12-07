import os
import subprocess
import sys
import time

folder = os.path.dirname(os.path.abspath(__file__))

steps = [
    ("Tests", [sys.executable, "-m", "pytest", "tests", "-q", "-rs"]),
    ("Benchmark", [sys.executable, "-m", "evaluation.benchmark"]),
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
