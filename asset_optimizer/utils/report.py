"""Optimization report data model and CSV/HTML exporters.

PDF export is intentionally *not* implemented: Blender's bundled Python has no
PDF library and pulling one in would make installation fragile. A styled,
self-contained HTML report (openable in any browser and printable to PDF) is
used instead. See the README "Known Limitations" section.
"""

from __future__ import annotations

import csv
import datetime as _dt
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Dict, List, Tuple

from .stats import SceneStats, human_bytes

if TYPE_CHECKING:  # pragma: no cover - typing only
    pass


@dataclass
class OptimizationReport:
    """Everything needed to render a before/after optimization report."""

    target: str
    before: SceneStats
    after: SceneStats
    operations: Dict[str, int] = field(default_factory=dict)
    duration_seconds: float = 0.0
    blender_version: str = ""
    score_before: int = 0
    score_after: int = 0
    grade_before: str = ""
    grade_after: str = ""
    timestamp: str = field(
        default_factory=lambda: _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )

    def summary_rows(self) -> List[Tuple[str, str, str]]:
        """Return ``(metric, before, after)`` rows for tabular output."""
        b, a = self.before, self.after
        return [
            ("Objects", f"{b.object_count:,}", f"{a.object_count:,}"),
            ("Mesh objects", f"{b.mesh_count:,}", f"{a.mesh_count:,}"),
            ("Vertices", f"{b.vertex_count:,}", f"{a.vertex_count:,}"),
            ("Triangles", f"{b.triangle_count:,}", f"{a.triangle_count:,}"),
            ("N-gons", f"{b.ngon_count:,}", f"{a.ngon_count:,}"),
            ("Materials", f"{b.material_count:,}", f"{a.material_count:,}"),
            (
                "Duplicate materials",
                f"{b.duplicate_material_count:,}",
                f"{a.duplicate_material_count:,}",
            ),
            (
                "Unapplied scale",
                f"{b.unapplied_scale_count:,}",
                f"{a.unapplied_scale_count:,}",
            ),
            (
                "Est. GPU memory",
                human_bytes(b.estimated_bytes),
                human_bytes(a.estimated_bytes),
            ),
            (
                "Optimization score",
                f"{self.score_before} ({self.grade_before})",
                f"{self.score_after} ({self.grade_after})",
            ),
        ]


def write_csv(report: OptimizationReport, filepath: str) -> None:
    """Write the report as a CSV file."""
    with open(filepath, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["Asset Optimizer Report"])
        writer.writerow(["Timestamp", report.timestamp])
        writer.writerow(["Target", report.target])
        writer.writerow(["Blender", report.blender_version])
        writer.writerow(["Duration (s)", f"{report.duration_seconds:.2f}"])
        writer.writerow([])
        writer.writerow(["Metric", "Before", "After"])
        for row in report.summary_rows():
            writer.writerow(row)
        writer.writerow([])
        writer.writerow(["Operation", "Count"])
        for name, count in report.operations.items():
            writer.writerow([name, count])


def _html_escape(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def write_html(report: OptimizationReport, filepath: str) -> None:
    """Write the report as a styled, self-contained HTML file."""
    rows_html = "\n".join(
        f"<tr><td>{_html_escape(m)}</td><td>{_html_escape(b)}</td>"
        f"<td>{_html_escape(a)}</td></tr>"
        for m, b, a in report.summary_rows()
    )
    ops_html = "\n".join(
        f"<tr><td>{_html_escape(name)}</td><td>{count:,}</td></tr>"
        for name, count in report.operations.items()
    ) or '<tr><td colspan="2">No operations were run.</td></tr>'

    tri_saved = report.before.triangle_count - report.after.triangle_count
    mem_saved = report.before.estimated_bytes - report.after.estimated_bytes

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Asset Optimizer Report</title>
<style>
  :root {{ color-scheme: light dark; }}
  body {{ font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
         margin: 0; padding: 2rem; background: #f5f5f7; color: #1d1d1f; }}
  @media (prefers-color-scheme: dark) {{
    body {{ background: #1c1c1e; color: #f2f2f7; }}
    .card {{ background: #2c2c2e !important; }}
    th {{ background: #3a3a3c !important; }}
    td, th {{ border-color: #3a3a3c !important; }}
  }}
  .card {{ background: #fff; border-radius: 12px; padding: 1.5rem 2rem;
          max-width: 820px; margin: 0 auto 1.5rem; box-shadow: 0 1px 4px rgba(0,0,0,.08); }}
  h1 {{ margin: 0 0 .25rem; font-size: 1.6rem; }}
  .meta {{ color: #86868b; font-size: .9rem; margin-bottom: 1rem; }}
  .badges {{ display: flex; gap: 1rem; flex-wrap: wrap; margin: 1rem 0; }}
  .badge {{ flex: 1 1 120px; text-align: center; padding: 1rem;
           border-radius: 10px; background: rgba(120,120,128,.12); }}
  .badge .value {{ font-size: 1.6rem; font-weight: 700; }}
  .badge .label {{ font-size: .8rem; color: #86868b; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: .5rem; }}
  th, td {{ text-align: left; padding: .55rem .75rem; border-bottom: 1px solid #e5e5ea; }}
  th {{ background: #f0f0f5; font-weight: 600; }}
  td:nth-child(2), td:nth-child(3) {{ font-variant-numeric: tabular-nums; }}
</style>
</head>
<body>
  <div class="card">
    <h1>Asset Optimizer Report</h1>
    <div class="meta">{_html_escape(report.timestamp)} &middot;
      Target: {_html_escape(report.target)} &middot;
      Blender {_html_escape(report.blender_version)} &middot;
      {report.duration_seconds:.2f}s</div>
    <div class="badges">
      <div class="badge"><div class="value">{report.score_before} &rarr; {report.score_after}</div>
        <div class="label">Score ({_html_escape(report.grade_before)} &rarr; {_html_escape(report.grade_after)})</div></div>
      <div class="badge"><div class="value">{tri_saved:,}</div>
        <div class="label">Triangles removed</div></div>
      <div class="badge"><div class="value">{human_bytes(max(mem_saved, 0))}</div>
        <div class="label">Est. memory saved</div></div>
    </div>
  </div>
  <div class="card">
    <h2>Before / After</h2>
    <table>
      <thead><tr><th>Metric</th><th>Before</th><th>After</th></tr></thead>
      <tbody>
{rows_html}
      </tbody>
    </table>
  </div>
  <div class="card">
    <h2>Operations Performed</h2>
    <table>
      <thead><tr><th>Operation</th><th>Count</th></tr></thead>
      <tbody>
{ops_html}
      </tbody>
    </table>
  </div>
</body>
</html>
"""
    with open(filepath, "w", encoding="utf-8") as handle:
        handle.write(html)
