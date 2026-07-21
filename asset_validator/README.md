# Asset Validator

Validate meshes and objects against production rules, get a color-coded HTML/CSV
report, and apply safe automatic fixes.

Part of the [Blender Pipeline Toolkit](../README.md).

---

## Checks

| Category | Severity | Detects |
|----------|----------|---------|
| negative-scale | Error | Any negative scale axis |
| unapplied-scale | Warning | Scale not applied (≠ 1) |
| missing-uv | Warning | Mesh has no UV map |
| multiple-uv | Info | More than one UV map |
| no-material | Warning | No material assigned |
| ngons | Warning | Faces with > 4 vertices |
| non-manifold | Warning | Non-manifold edges |
| loose-geometry | Warning | Loose vertices / wire edges |
| zero-area | Warning | Degenerate (zero-area) faces |
| inverted-normals | Error | Negative signed volume on closed meshes |
| poly-budget | Warning | Triangle count over a configurable budget |
| default-name / invalid-name / duplicate-name | Warning/Info | Naming convention issues |

## Auto-fix (safe subset)

- **Apply scale**
- **Recalculate normals** (fixes inverted normals on closed meshes)
- **Remove loose geometry**

Ambiguous problems (retopology, renaming, adding UVs) are intentionally left to
the artist.

---

## Installation

1. Build the zip: `python asset_validator/build.py`
2. Blender **4.4+**: `Edit ▸ Preferences ▸ Add-ons ▸ Install from Disk…` → pick
   `dist/asset_validator-1.0.0.zip`, enable it.
3. 3D Viewport sidebar (**N**) → **Validate** tab.

## Usage

1. Choose scope (Selected / Whole Scene) and toggle the checks you want.
2. Click **Validate** — the panel shows error/warning/info counts and the first
   findings; enable **Reporting** for a full HTML/CSV export.
3. Optionally click **Auto-Fix** to apply the safe fixes, then it re-validates.

---

## Folder structure

```text
asset_validator/
├── __init__.py
├── operators/      validate_ops.py (validate + autofix)
├── panels/         main_panel.py
├── properties/     settings.py
├── preferences/    prefs.py
├── utils/
│   ├── checks.py       # all validation checks (Issue registry)
│   ├── fixes.py        # safe auto-fixes
│   └── report.py       # CSV + HTML report
├── tests/          test_headless.py
├── build.py
└── README.md
```

---

## Testing

```bash
blender --background --python asset_validator/tests/test_headless.py
```

Builds a scene with known defects (inverted normals, unapplied scale, n-gon,
loose vertex, default name, missing UV/material) and asserts each is detected,
then that Auto-Fix resolves the fixable ones.

---

## Known limitations

- **Inverted normals** are detected via signed volume, which is only reliable on
  closed, fully-manifold meshes; open meshes are skipped for that check.
- Naming rules are a sensible default (no spaces/special chars, no generic
  names); project-specific regex configuration is a planned addition.
- Auto-fix covers scale/normals/loose only by design.

## Future improvements

- Configurable naming regex and per-project rule presets.
- Click-to-select the offending object from the report.
- UV overlap / density checks.

## License

MIT — see the repository root.
