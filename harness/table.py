"""Write the results table into README.md from results/*.json (written by aws.sh)."""

import json
import pathlib
import statistics

ROOT = pathlib.Path(__file__).resolve().parent.parent
START, END = "<!-- results:start -->", "<!-- results:end -->"


def row(result: dict) -> str:
    calls = result["calls"]
    cold = calls[0]
    warm = [c["duration_ms"] for c in calls[1:] if c["ok"] and c["duration_ms"]]
    library = ", ".join(p for p in result["packages"] if not p.startswith("awslambdaric"))
    status = "✅ passed" if result["passed"] else "❌ failed"
    cold_s = f"{cold['duration_ms'] / 1000:.1f} s" if cold["ok"] else "failed"
    warm_s = f"{statistics.median(warm) / 1000:.1f} s" if warm else "-"
    browser = result.get("browser") or f"Chrome {result['chrome']}"
    return (
        f"| [{result['recipe']}](recipes/{result['recipe']}) | {library} | {browser} "
        f"| {status} | {cold_s} | {warm_s} | {result['date']} |"
    )


def main() -> None:
    results = [json.loads(p.read_text()) for p in sorted((ROOT / "results").glob("*.json"))]
    table = "\n".join(
        [
            "| Recipe | Library | Browser | Real Lambda | Cold call | Warm call (median of 5) | Tested |",
            "| --- | --- | --- | --- | --- | --- | --- |",
            *(row(r) for r in results),
        ]
    )
    readme = ROOT / "README.md"
    text = readme.read_text()
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    readme.write_text(f"{head}{START}\n{table}\n{END}{tail}")


if __name__ == "__main__":
    main()
