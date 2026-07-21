# Pipeline Dashboard

A single hub panel that shows a **live scene overview** and a **one-click
launcher** for every other tool in the Blender Pipeline Toolkit — with no hard
dependency on them.

Part of the [Blender Pipeline Toolkit](../README.md).

---

## Features

- **Scene overview**: objects, meshes, triangles, materials (refresh on demand).
- **Tool launcher**: a button for each toolkit add-on that is installed; missing
  tools are shown greyed out. Detection is dynamic — install or remove an add-on
  and the dashboard updates.
- Zero coupling: the dashboard detects sibling add-ons by their registered
  operator types, so it works whether you have 1 or all 9 installed.

Launchable tools: Asset Optimizer, PBR Material Creator, Batch I/O Manager, Asset
Validator, Render Automation, Scene Builder, Unreal Export, Three.js Export,
Photogrammetry Cleanup.

---

## Installation

1. Build the zip: `python pipeline_dashboard/build.py`
2. Blender **4.4+**: `Edit ▸ Preferences ▸ Add-ons ▸ Install from Disk…` → pick
   `dist/pipeline_dashboard-1.0.0.zip`, enable it.
3. 3D Viewport sidebar (**N**) → **Pipeline** tab.
4. Install the other toolkit add-ons to light up their launcher buttons.

---

## Folder structure

```text
pipeline_dashboard/
├── __init__.py
├── operators/      dashboard_ops.py (refresh stats, about)
├── panels/         main_panel.py (overview + launcher)
├── properties/     settings.py
├── preferences/    prefs.py
├── utils/
│   └── integration.py  # tool registry + install detection + scene stats
├── tests/          test_headless.py
├── build.py
└── README.md
```

---

## Testing

```bash
blender --background --python pipeline_dashboard/tests/test_headless.py
```

Verifies scene-stat computation and that tool detection flips correctly as an
add-on is registered and unregistered.

---

## Known limitations

- Launcher buttons trigger each tool's **primary** operator with its current
  settings; per-tool configuration still lives in that tool's own panel.
- The overview stats are computed on demand (Refresh), not live every redraw, to
  stay fast on large scenes.
- Cannot programmatically switch the N-panel tab to a launched tool (Blender API
  limitation); its panel is in its own sidebar tab.

## Future improvements

- Saveable multi-tool "pipeline recipes" (validate → optimize → export).
- Inline per-tool quick settings.
- Health badges (e.g. validation score) per tool.

## License

MIT — see the repository root.
