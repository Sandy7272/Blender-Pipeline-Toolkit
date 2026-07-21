# Asset Optimizer

A production-ready Blender add-on that cleans, optimizes and **scores** meshes
and scenes for real-time engines (Unreal, Unity, Godot, Three.js, WebGL).

It is the first tool in the [Blender Pipeline Toolkit](../README.md) and is built
to the standard of a commercial Blender Market product: modular architecture,
type hints, logging, exception handling, undo support, a non-blocking modal UI
with progress + cancel, and a headless test suite.

---

## Features

**Mesh cleanup** (bmesh-based, per object)
- Merge vertices by distance (weld doubles)
- Delete loose geometry (stray verts / wire edges)
- Recalculate normals (consistent outward facing)
- Dissolve degenerate geometry (zero-area faces / zero-length edges)
- Triangulate (recommended for export)

**Objects & materials**
- Delete hidden meshes, childless empties, cameras, lights
- Merge duplicate materials (`Name.001` → `Name`) to cut draw calls

**Transforms & modifiers**
- Apply location / rotation / scale (independently)
- Apply modifiers
- Multi-user meshes are automatically skipped to avoid corrupting shared data

**Analysis & scoring**
- Per-target polygon budgets (see [Target presets](#target-presets))
- Optimization **score 0–100** with a letter grade and actionable suggestions
- Estimated GPU-memory footprint
- Before/after CSV and self-contained HTML reports

**Engineering**
- Non-blocking **modal** operation with a progress cursor and **ESC to cancel**
- Runs synchronously in `--background` / scripts via the same pipeline
- Full **undo** support
- Handles large scenes (time-budgeted batching keeps the UI responsive)

---

## Installation

1. Download or build a zip of the `asset_optimizer/` folder (see
   [Packaging](#packaging)).
2. In Blender **4.4+**: `Edit ▸ Preferences ▸ Add-ons ▸ Install from Disk…`
3. Select the zip and enable **Asset Optimizer**.
4. Open the 3D Viewport sidebar (press **N**) and select the **Optimize** tab.

> Requires Blender 4.4 or newer (Python 3.11).

---

## Usage

1. Select objects (or set scope to **Whole Scene**).
2. Choose a **Target** engine — this sets the polygon budget used for scoring.
3. Click **Analyze** to see the score, statistics and suggestions (nothing is
   modified).
4. Toggle the cleanup options you want in the sub-panels.
5. Click **Optimize**. Watch the progress cursor; press **ESC** to cancel.
6. (Optional) Enable **Reporting** to write a CSV/HTML before-after report.

---

## Target presets

| Target            | Triangle budget (per asset) |
| ----------------- | --------------------------- |
| Generic           | 150,000                     |
| Unreal Engine 5   | 120,000                     |
| Unity             | 80,000                      |
| Godot             | 60,000                      |
| Three.js          | 50,000                      |
| WebGL / Mobile    | 30,000                      |

Budgets drive the scoring penalty and the LOD/decimation suggestions. They are
defined in [`utils/stats.py`](utils/stats.py) (`TARGET_PRESETS`) and are easy to
tune.

---

## Folder structure

```text
asset_optimizer/
├── __init__.py              # bl_info, register/unregister orchestration
├── operators/
│   ├── analyze.py           # AO_OT_analyze — scoring, no data changes
│   ├── optimize.py          # AO_OT_optimize — modal + background operator
│   └── job.py               # OptimizeJob — resumable pipeline (shared logic)
├── panels/
│   └── main_panel.py        # N-panel UI + collapsible sub-panels
├── properties/
│   └── settings.py          # AO_Settings PropertyGroup (Scene.asset_optimizer)
├── preferences/
│   └── prefs.py             # AO_Preferences (log level)
├── utils/
│   ├── logging_setup.py     # shared logger
│   ├── mesh_ops.py          # bmesh cleanup primitives
│   ├── scene_ops.py         # object/scene cleanup, transforms, modifiers
│   ├── stats.py             # analysis, memory estimate, scoring, presets
│   └── report.py            # OptimizationReport + CSV/HTML exporters
├── icons/                   # (uses built-in Blender icons; drop customs here)
├── tests/
│   └── test_headless.py     # headless integration tests
└── README.md
```

### Architecture notes

The **utils** layer is deliberately decoupled from Blender's operator/UI system
and operates on mesh *data* through `bmesh` (no mode switching, no active-object
requirement). This is what makes the tool fast, safe to run on thousands of
objects, and fully testable in `--background`.

The **`OptimizeJob`** class ([`operators/job.py`](operators/job.py)) is the heart
of the design: it exposes the run as `prepare() → step_batch() → finalize()` so
the interactive modal operator and the synchronous/background path share the
exact same code — only the *driving loop* differs.

---

## Testing

The add-on ships with a headless integration suite that builds a synthetic scene
with known defects and asserts the outcomes.

```bash
blender --background --python asset_optimizer/tests/test_headless.py
```

Exit code is non-zero on any failure, so it drops straight into CI. The suite
covers: analyze scoring, vertex merging, loose-geometry deletion, triangulation,
scale application, duplicate-material merging, and report file generation.

---

## Packaging

From the repository root:

```bash
python asset_optimizer/build.py        # writes dist/asset_optimizer-<ver>.zip
```

The resulting zip installs directly via *Install from Disk*.

---

## Known limitations

- **PDF reports** are not generated. Blender's bundled Python has no PDF library;
  a styled, self-contained **HTML** report is produced instead (print-to-PDF from
  any browser). See [`utils/report.py`](utils/report.py).
- **Applying transforms/modifiers on multi-user (linked) meshes is skipped** by
  design, to avoid corrupting shared data.
- A single Optimize run is **one undo step**; undoing reverts the whole run.
- Memory figures are **estimates** for guidance, not exact VRAM usage.
- The modal progress cursor updates between batches; extremely heavy single
  meshes are processed atomically (cannot be interrupted mid-mesh).

---

## Future improvements

- Automatic **LOD chain** generation (decimate to N levels).
- **Convex/collision** mesh generation for Unreal/Unity export.
- Per-object **decimation** with a quality target rather than manual triangulate.
- Packaging as a Blender 4.2+ **extension** (`blender_manifest.toml`) alongside
  the legacy `bl_info` add-on.
- Optional **PDF** export via a lightweight vendored writer.

---

## License

MIT — see the repository root.
