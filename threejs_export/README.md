# Three.js Export Toolkit

Export a **web-optimized GLB** (Y-up, optional Draco compression) plus a
**ready-to-run Three.js viewer** and a README with further-optimization commands.

Part of the [Blender Pipeline Toolkit](../README.md).

---

## Features

- **GLB export** tuned for the web: Y-up conversion, apply-modifiers, **Draco**
  mesh compression with an adjustable level.
- **HTML viewer** generation: Three.js (from CDN via import map) with
  `OrbitControls`, `RoomEnvironment` image-based lighting, `DRACOLoader`, and an
  **auto-framed camera**.
- **README** generation with `python -m http.server` run instructions and the
  exact **glTF-Transform** commands for meshopt + KTX2 (which Blender can't do).

---

## Installation

1. Build the zip: `python threejs_export/build.py`
2. Blender **4.4+**: `Edit ▸ Preferences ▸ Add-ons ▸ Install from Disk…` → pick
   `dist/threejs_export-1.0.0.zip`, enable it.
3. 3D Viewport sidebar (**N**) → **Three.js** tab.

## Usage

1. Choose scope and an export folder.
2. Toggle Draco / viewer / README.
3. Click **Export for Web**.
4. Serve the folder and open `viewer.html`:
   ```bash
   python -m http.server 8000    # then open http://localhost:8000/viewer.html
   ```

---

## Folder structure

```text
threejs_export/
├── __init__.py
├── operators/      export_ops.py
├── panels/         main_panel.py
├── properties/     settings.py
├── preferences/    prefs.py
├── utils/
│   ├── gltf_export.py  # GLB export with Draco
│   └── viewer.py       # HTML viewer + README generation
├── tests/          test_headless.py
├── build.py
└── README.md
```

---

## Testing

```bash
blender --background --python threejs_export/tests/test_headless.py
```

Exports Draco and non-Draco GLBs (verifying the glTF binary magic) and checks the
generated viewer references the model and wires up GLTFLoader/DRACOLoader.

---

## Known limitations

- The viewer loads Three.js and the Draco decoder **from CDNs** (unpkg, gstatic),
  so first load needs an internet connection. Vendoring them locally is a planned
  option.
- Blender's exporter provides **Draco but not meshopt or KTX2** — those are
  documented as a `gltf-transform` post step in the generated README.
- Browsers block `file://` module loading; the viewer must be **served** (the
  README explains how).

## Future improvements

- Option to vendor Three.js + Draco decoder locally for offline viewers.
- One-click `gltf-transform` invocation when the CLI is installed.
- Animation playback controls in the viewer.

## License

MIT — see the repository root.
