"""Write the results into README.md from results/*.json (written by aws.sh):
a grid of libraries against browsers, then the details of every recipe."""

import json
import pathlib
import statistics

ROOT = pathlib.Path(__file__).resolve().parent.parent


def browser_of(result: dict) -> str:
    return result.get("browser") or f"Chrome {result['chrome']}"


def library_of(result: dict) -> str:
    """The recipe's library: the first package in its requirements.txt."""
    return next(p for p in result["packages"] if not p.startswith("awslambdaric"))


def grid(results: list[dict]) -> str:
    support = json.loads((ROOT / "harness" / "support.json").read_text())
    browsers = support["browsers"]
    cells = {}
    versions = {}
    for r in results:
        name, _, version = library_of(r).partition("==")
        versions[name] = version
        mark = "✅" if r["passed"] else "❌"
        cells[(name, browser_of(r).split()[0])] = f"[{mark}](recipes/{r['recipe']})"
    lines = [
        "| Library | " + " | ".join(browsers) + " |",
        "| --- |" + " --- |" * len(browsers),
    ]
    for name in sorted(set(versions) | set(support["libraries"]), key=str.lower):
        supported = support["libraries"].get(name, [])
        row = [
            cells.get((name, b)) or ("–" if b in supported else "n/a")
            for b in browsers
        ]
        label = f"{name} {versions[name]}" if name in versions else name
        lines.append(f"| {label} | " + " | ".join(row) + " |")
    lines.append("")
    lines.append("✅ passes on Lambda, ❌ fails, – not tested yet, n/a the library cannot drive that browser.")
    return "\n".join(lines)


def left_behind(result: dict) -> str:
    """What the first five calls left for the sixth: live processes (zombies
    hold no memory) and files in /tmp, as harness/probe.py logged them."""
    state = result["calls"][-1].get("left_before")
    if state is None:
        return "-"
    live = sum(n for name, n in state["processes"].items() if not name.endswith("(zombie)"))
    parts = []
    if live:
        parts.append(f"{live} process{'es' if live > 1 else ''} ({state['rss_mb']:,.0f} MB)")
    if state["tmp_mb"] >= 1:
        parts.append(f"/tmp {state['tmp_mb']:,.0f} MB")
    return ", ".join(parts) or "nothing"


def peak_memory(result: dict) -> str:
    peaks = [c["max_memory_mb"] for c in result["calls"] if c.get("max_memory_mb")]
    return f"{max(peaks):,} MB" if peaks else "-"


def details(results: list[dict]) -> str:
    lines = [
        "| Recipe | Library | Browser | Real Lambda | Cold call | Warm call (median of 5) "
        "| Peak memory | Left behind after 5 calls | Tested |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in results:
        cold = r["calls"][0]
        warm = [c["duration_ms"] for c in r["calls"][1:] if c["ok"] and c["duration_ms"]]
        status = "✅ passed" if r["passed"] else "❌ failed"
        cold_s = f"{cold['duration_ms'] / 1000:.1f} s" if cold["ok"] else "failed"
        warm_s = f"{statistics.median(warm) / 1000:.1f} s" if warm else "-"
        lines.append(
            f"| [{r['recipe']}](recipes/{r['recipe']}) | {library_of(r)} | {browser_of(r)} "
            f"| {status} | {cold_s} | {warm_s} | {peak_memory(r)} | {left_behind(r)} | {r['date']} |"
        )
    return "\n".join(lines)


def replace(text: str, marker: str, content: str) -> str:
    start, end = f"<!-- {marker}:start -->", f"<!-- {marker}:end -->"
    head, rest = text.split(start, 1)
    _, tail = rest.split(end, 1)
    return f"{head}{start}\n{content}\n{end}{tail}"


def main() -> None:
    results = [json.loads(p.read_text()) for p in sorted((ROOT / "results").glob("*.json"))]
    readme = ROOT / "README.md"
    text = readme.read_text()
    text = replace(text, "grid", grid(results))
    text = replace(text, "results", details(results))
    readme.write_text(text)


if __name__ == "__main__":
    main()
