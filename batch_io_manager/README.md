# Batch I/O Manager

Batch-import and batch-export 3D assets across many formats, with post-import
cleanup, per-file collections, non-blocking progress and CSV reporting.

Part of the [Blender Pipeline Toolkit](../README.md).

---

## Features

**Import** an entire folder (optionally recursive):
- FBX, OBJ, glTF/GLB, STL, PLY, USD, Alembic
- Uses the modern native importer where available, with a legacy fallback
- Post-process each imported file:
  - Move to origin
  - Apply transforms (location/rotation/scale)
  - Put objects into a **collection named after the file**
  - Rename objects after the file

**Export** selected objects or the whole scene:
- GLB, glTF, FBX, OBJ, USD, STL, PLY
- **Single combined file** or **one file per object**

**Engineering**
- Non-blocking modal progress with **ESC to cancel**
- Runs synchronously in `--background` / scripts
- Never aborts a batch on one bad file — failures are logged and reported
- Optional **CSV report** (per-file status, object count, timing)

---

## Installation

1. Build the zip: `python batch_io_manager/build.py`
2. Blender **4.4+**: `Edit ▸ Preferences ▸ Add-ons ▸ Install from Disk…` → pick
   `dist/batch_io_manager-1.0.0.zip`, enable it.
3. 3D Viewport sidebar (**N**) → **Batch I/O** tab.

## Usage

**Import:** set the folder, tick the formats to include, choose post-process
options, click **Import Folder**.

**Export:** set the folder and format, choose scope (Selected / Whole Scene) and
mode (Single File / File per Object), click **Export**.

---

## Folder structure

```text
batch_io_manager/
├── __init__.py
├── operators/      batch_ops.py (import+export), job.py (pipeline)
├── panels/         main_panel.py
├── properties/     settings.py
├── preferences/    prefs.py
├── utils/
│   ├── formats.py      # version-tolerant import/export operator registry
│   ├── transforms.py   # move to origin, apply transforms, collections
│   └── report.py       # CSV report
├── tests/          test_headless.py
├── build.py
└── README.md
```

---

## Testing

```bash
blender --background --python batch_io_manager/tests/test_headless.py
```

Round-trips OBJ / PLY / GLB (export → import), plus per-object export and
auto-collection grouping.

---

## Known limitations

- **FBX / USD / Alembic** depend on the bundled importers/exporters shipping in
  your Blender build. FBX is auto-enabled; USD/Alembic require a build compiled
  with them (official builds include both).
- Import/export uses each format's **default options**; format-specific tuning
  (e.g. FBX axis, glTF Draco) is a planned addition.
- Combined export writes one file for the whole selection; material/texture
  packing follows each exporter's defaults.

## Future improvements

- Per-format option presets (axis conversion, Draco/Meshopt, USD flavor).
- Filename-pattern renaming with tokens.
- Import de-duplication and unit auto-scaling.

## License

MIT — see the repository root.
