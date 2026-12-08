def avg(values):
    nums = [v for v in values if v is not None]
    if not nums:
        return None
    return sum(nums) / len(nums)


def summarize(results):
    runs = len(results)
    if runs == 0:
        return {
            "runs": 0,
            "success_rate": 0.0,
            "execution_time": None,
            "iterations": None,
            "backtracks": None,
            "generations": None,
            "fitness_evaluations": None,
            "failures": [],
        }
    solved = sum(1 for r in results if r.get("solved"))
    failures = []
    for idx, r in enumerate(results, 1):
        if not r.get("solved"):
            m = r.get("metrics") or {}
            failures.append({
                "run": idx,
                "status": r.get("status") or "unknown",
                "error": r.get("error"),
                "execution_time": r.get("execution_time"),
                "iterations": r.get("iterations"),
                "best_fitness": m.get("best_fitness"),
            })
    return {
        "runs": runs,
        "success_rate": (solved / runs) * 100,
        "execution_time": avg([r.get("execution_time") for r in results]),
        "iterations": avg([r.get("iterations") for r in results]),
        "backtracks": avg([(r.get("metrics") or {}).get("backtracks") for r in results]),
        "generations": avg([(r.get("metrics") or {}).get("generations") for r in results]),
        "fitness_evaluations": avg([(r.get("metrics") or {}).get("fitness_evaluations") for r in results]),
        "failures": failures,
    }


def fmt(val, is_pct=False, is_time=False):
    if val is None:
        return "-"
    if is_pct:
        return f"{val:.1f}%"
    if is_time:
        return f"{val:.3f}s"
    if isinstance(val, float):
        return f"{val:.1f}"
    return str(val)


def format_table(rows):
    headers = ["algorithm", "runs", "success %", "avg time", "avg iterations", "backtracks", "generations", "evaluations"]
    items = rows.items() if isinstance(rows, dict) else [(r.get("algorithm", ""), r) for r in rows]
    table = [headers]
    for name, s in items:
        if not s or s.get("status") == "not_available":
            table.append([name, "not available", "-", "-", "-", "-", "-", "-"])
        else:
            table.append([
                name,
                str(s.get("runs", 0)),
                fmt(s.get("success_rate"), is_pct=True),
                fmt(s.get("execution_time"), is_time=True),
                fmt(s.get("iterations")),
                fmt(s.get("backtracks")),
                fmt(s.get("generations")),
                fmt(s.get("fitness_evaluations")),
            ])
    widths = [max(len(row[i]) for row in table) for i in range(len(headers))]
    lines = []
    for idx, row in enumerate(table):
        lines.append(" | ".join(row[i].ljust(widths[i]) for i in range(len(headers))))
        if idx == 0:
            lines.append("-+-".join("-" * w for w in widths))
    return "\n".join(lines)


def format_failures(rows):
    items = rows.items() if isinstance(rows, dict) else [(r.get("algorithm", ""), r) for r in rows]
    lines = []
    for name, s in items:
        if not s:
            continue
        for f in s.get("failures", []):
            parts = []
            if f.get("execution_time") is not None:
                parts.append(f"time={f['execution_time']:.2f}s")
            if f.get("iterations") is not None:
                parts.append(f"iterations={f['iterations']}")
            if f.get("best_fitness") is not None:
                parts.append(f"best_fitness={f['best_fitness']}")
            if f.get("error"):
                parts.append(f"error={f['error']}")
            extra = f" ({', '.join(parts)})" if parts else ""
            lines.append(f"  {name} - puzzle #{f['run']}: {f['status']}{extra}")
    if not lines:
        return ""
    return "Failures:\n" + "\n".join(lines)
