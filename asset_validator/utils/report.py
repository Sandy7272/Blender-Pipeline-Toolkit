"""Validation report: grouping, CSV and self-contained HTML exporters."""

from __future__ import annotations

import csv
import datetime as _dt
from collections import Counter
from typing import Dict, List

from .checks import ERROR, INFO, WARNING, Issue


def counts_by_severity(issues: List[Issue]) -> Dict[str, int]:
    counter = Counter(issue.severity for issue in issues)
    return {ERROR: counter.get(ERROR, 0),
            WARNING: counter.get(WARNING, 0),
            INFO: counter.get(INFO, 0)}


def _timestamp() -> str:
    return _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def write_csv(issues: List[Issue], filepath: str) -> None:
    with open(filepath, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["Asset Validation Report", _timestamp()])
        counts = counts_by_severity(issues)
        writer.writerow(["Errors", counts[ERROR], "Warnings", counts[WARNING],
                         "Info", counts[INFO]])
        writer.writerow([])
        writer.writerow(["Severity", "Object", "Category", "Message"])
        for issue in issues:
            writer.writerow([issue.severity, issue.obj, issue.category, issue.message])


def _esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def write_html(issues: List[Issue], filepath: str) -> None:
    counts = counts_by_severity(issues)
    colors = {ERROR: "#d9534f", WARNING: "#f0ad4e", INFO: "#5bc0de"}
    rows = "\n".join(
        f'<tr><td><span class="pill" style="background:{colors[i.severity]}">'
        f"{i.severity}</span></td><td>{_esc(i.obj)}</td>"
        f"<td>{_esc(i.category)}</td><td>{_esc(i.message)}</td></tr>"
        for i in issues
    ) or '<tr><td colspan="4">No issues found. </td></tr>'

    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Asset Validation Report</title>
<style>
  :root {{ color-scheme: light dark; }}
  body {{ font-family: system-ui, Segoe UI, Roboto, sans-serif; margin: 0;
         padding: 2rem; background: #f5f5f7; color: #1d1d1f; }}
  @media (prefers-color-scheme: dark) {{
    body {{ background: #1c1c1e; color: #f2f2f7; }}
    .card {{ background: #2c2c2e !important; }}
    th {{ background: #3a3a3c !important; }} td, th {{ border-color: #3a3a3c !important; }}
  }}
  .card {{ background: #fff; border-radius: 12px; padding: 1.5rem 2rem;
          max-width: 900px; margin: 0 auto 1.5rem; box-shadow: 0 1px 4px rgba(0,0,0,.08); }}
  h1 {{ margin: 0 0 .25rem; }} .meta {{ color: #86868b; font-size: .9rem; }}
  .badges {{ display: flex; gap: 1rem; margin: 1rem 0; }}
  .badge {{ flex: 1; text-align: center; padding: 1rem; border-radius: 10px;
           background: rgba(120,120,128,.12); }}
  .badge .value {{ font-size: 1.6rem; font-weight: 700; }}
  .badge .label {{ font-size: .8rem; color: #86868b; }}
  table {{ width: 100%; border-collapse: collapse; }}
  th, td {{ text-align: left; padding: .5rem .7rem; border-bottom: 1px solid #e5e5ea; }}
  th {{ background: #f0f0f5; }}
  .pill {{ color: #fff; padding: .1rem .5rem; border-radius: 999px; font-size: .75rem; }}
</style></head><body>
  <div class="card">
    <h1>Asset Validation Report</h1>
    <div class="meta">{_timestamp()}</div>
    <div class="badges">
      <div class="badge"><div class="value" style="color:{colors[ERROR]}">{counts[ERROR]}</div><div class="label">Errors</div></div>
      <div class="badge"><div class="value" style="color:{colors[WARNING]}">{counts[WARNING]}</div><div class="label">Warnings</div></div>
      <div class="badge"><div class="value" style="color:{colors[INFO]}">{counts[INFO]}</div><div class="label">Info</div></div>
    </div>
  </div>
  <div class="card">
    <table><thead><tr><th>Severity</th><th>Object</th><th>Category</th><th>Message</th></tr></thead>
    <tbody>
{rows}
    </tbody></table>
  </div>
</body></html>
"""
    with open(filepath, "w", encoding="utf-8") as handle:
        handle.write(html)
