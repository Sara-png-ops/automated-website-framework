"""Build HTML and JSON reports from real pytest results."""
from __future__ import annotations

import json
import os
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import datetime
from html import escape
from pathlib import Path

OUTCOMES = ("passed", "failed", "error", "skipped", "xfailed", "xpassed")


@dataclass
class TestResult:
    __test__ = False  # not a pytest test class

    name: str
    outcome: str
    duration: float = 0.0
    message: str = ""
    screenshot: str = ""


def summarise(results: list[TestResult]) -> dict[str, int]:
    counts = Counter(r.outcome for r in results)
    return {"total": len(results), **{name: counts[name] for name in OUTCOMES}}


def _row(result: TestResult, report_dir: Path) -> str:
    details = ""
    if result.message:
        details += f"<details><summary>Details</summary><pre>{escape(result.message)}</pre></details>"
    if result.screenshot:
        link = Path(os.path.relpath(result.screenshot, report_dir)).as_posix()
        details += f'<a href="{escape(link)}">Screenshot</a>'
    return (
        f'<tr><td>{escape(result.name)}</td>'
        f'<td class="{escape(result.outcome)}">{escape(result.outcome.upper())}</td>'
        f"<td>{result.duration:.2f}s</td><td>{details}</td></tr>"
    )


def generate_reports(results: list[TestResult], target: str, html_dir: Path,
                     json_dir: Path) -> tuple[Path, Path]:
    """Write a timestamped HTML report and matching JSON file; return their paths."""
    html_dir.mkdir(parents=True, exist_ok=True)
    json_dir.mkdir(parents=True, exist_ok=True)
    now = datetime.now()
    stamp = now.strftime("%Y%m%d_%H%M%S_%f")
    summary = summarise(results)

    json_path = json_dir / f"results_{stamp}.json"
    json_path.write_text(
        json.dumps(
            {"generated": now.isoformat(timespec="seconds"), "target": target,
             "summary": summary, "results": [asdict(r) for r in results]},
            indent=2,
        ),
        encoding="utf-8",
    )

    totals = " &middot; ".join(f"{key}: <b>{value}</b>" for key, value in summary.items())
    rows = "\n".join(_row(r, html_dir) for r in results)
    html_path = html_dir / f"report_{stamp}.html"
    html_path.write_text(
        f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Website Test Report</title>
<style>
body{{font-family:system-ui,sans-serif;margin:2rem;color:#1c2430}}
table{{border-collapse:collapse;width:100%}}
th,td{{border:1px solid #d5dae1;padding:.5rem;text-align:left;vertical-align:top;overflow-wrap:anywhere}}
th{{background:#f1f3f6}} pre{{white-space:pre-wrap}}
.passed{{color:#146c2e}} .failed,.error{{color:#b3261e}} .skipped,.xfailed,.xpassed{{color:#8a5a00}}
</style></head><body>
<h1>Website Test Report</h1>
<p>Target: {escape(target)}<br>Generated: {now:%Y-%m-%d %H:%M:%S}</p>
<p>{totals}</p>
<table><thead><tr><th>Test</th><th>Outcome</th><th>Duration</th><th>Details</th></tr></thead>
<tbody>
{rows}
</tbody></table>
</body></html>
""",
        encoding="utf-8",
    )
    return html_path, json_path
