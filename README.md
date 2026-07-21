# Blender Pipeline Toolkit

A collection of **production-grade Blender add-ons** for technical artists and
pipeline TDs. Each tool is built to commercial standards — modular architecture,
type hints, logging, exception handling, undo support, a non-blocking UI, and a
**headless test suite** — not tutorial scripts.

> Target: **Blender 4.4+** (developed and tested on **Blender 5.2 LTS**).

## Tools

| # | Tool | Status | Description |
|---|------|--------|-------------|
| 1 | **[Asset Optimizer](asset_optimizer/)** | ✅ `v1.0.0` | Clean, optimize and **score** meshes/scenes for real-time engines. |
| 2 | **[PBR Material Creator](pbr_material_creator/)** | ✅ `v1.0.0` | Auto-detect texture maps and build validated Principled BSDF graphs. |
| 3 | **[Batch I/O Manager](batch_io_manager/)** | ✅ `v1.0.0` | Multi-format batch import/export with transform normalization and reports. |
| 4 | **[Asset Validator](asset_validator/)** | ✅ `v1.0.0` | Mesh/UV/material/naming validation with HTML/CSV reports and auto-fix. |
| 5 | **[Render Automation](render_automation/)** | ✅ `v1.0.0` | Auto-framed standard views, turntables and thumbnails, batch rendering. |
| 6 | **[Scene Builder](scene_builder/)** | ✅ `v1.0.0` | One-click studio/product/outdoor lighting, world and camera setups. |
| 7 | **[Unreal Export Toolkit](unreal_export/)** | ✅ `v1.0.0` | Naming, transforms, UCX collision and UE-friendly FBX/glTF export. |
| 8 | **[Three.js Export Toolkit](threejs_export/)** | ✅ `v1.0.0` | Web-optimized GLB (Draco) export + ready-to-run HTML viewer. |
| 9 | **[Photogrammetry Cleanup](photogrammetry_cleanup/)** | ✅ `v1.0.0` | De-noise, repair and decimate scan meshes. |
| 10 | **[Pipeline Dashboard](pipeline_dashboard/)** | ✅ `v1.0.0` | Scene overview + one-click launcher that ties the whole toolkit together. |

## Shared architecture

Every add-on follows the same proven structure, so they read as one product:

```text
<addon>/
├── __init__.py          # bl_info, ordered register/unregister
├── operators/           # operators (+ resumable Job pipelines where heavy)
├── panels/              # N-panel UI, native look, collapsible sub-panels
├── properties/          # PropertyGroup on the Scene
├── preferences/         # AddonPreferences (log level)
├── utils/               # pure, bpy-decoupled logic (bmesh where possible)
├── tests/               # headless integration tests (run in --background)
├── icons/               # built-in icons; drop custom PNGs here
├── build.py             # zips the add-on into ../dist/
└── README.md
```

Key principles: **utils are decoupled from the UI** and operate on mesh *data*
via `bmesh` so they're fast and headless-testable; heavy operators expose a
resumable `prepare → step → finalize` pipeline shared by **both** a modal
(progress + ESC-cancel) path and a synchronous/background path.

## Repository layout

```text
Blender_Automation/
├── README.md            # this file
├── LICENSE              # MIT
├── dist/                # built, installable .zip files
├── asset_optimizer/     ├─ Tool 1
├── pbr_material_creator/│  Tool 2
├── batch_io_manager/    │  Tool 3
├── asset_validator/     │  Tool 4
├── render_automation/   │  Tool 5
├── scene_builder/       │  Tool 6
├── unreal_export/       │  Tool 7
├── threejs_export/      │  Tool 8
├── photogrammetry_cleanup/ Tool 9
└── pipeline_dashboard/  └─ Tool 10
```

## Quick start

Each tool builds and installs the same way. Example for the Asset Optimizer:

1. Build the zip: `python asset_optimizer/build.py`
   (no standalone Python? use Blender's bundled one, e.g.
   `"…/Blender 5.2/5.2/python/bin/python.exe" asset_optimizer/build.py`)
2. Blender: `Edit ▸ Preferences ▸ Add-ons ▸ Install from Disk…` → pick the zip
   from `dist/`.
3. Enable it, then open the 3D Viewport sidebar (**N**) and find the tool's tab.

Install the **Pipeline Dashboard** too — its **Pipeline** tab launches all the
others from one place.

## Testing

Every add-on ships a headless suite that runs inside `blender --background`:

```bash
blender --background --python <addon>/tests/test_headless.py
```

Each prints `RESULT: ALL TESTS PASSED` and exits non-zero on failure, so they
drop straight into CI.

## License

MIT — see [LICENSE](LICENSE).
