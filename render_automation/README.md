# Render Automation

Auto-frame a camera around your subject and batch-render standard views,
turntable sequences or a plain active-camera shot — with engine, resolution and
transparency presets — all non-blocking with progress and cancel.

Part of the [Blender Pipeline Toolkit](../README.md).

---

## Features

- **Standard views**: front, back, left, right, top, bottom, perspective — each
  auto-framed to fit the subject's bounding box.
- **Turntable**: N-frame rotation sequence (PNG image sequence).
- **Active camera**: single render from the scene camera.
- **Engines**: EEVEE, Cycles, Workbench (with sample control).
- **Resolution presets**: 512 / 1024 / 2K / 4K.
- **Transparent background** (alpha film).
- **Formats**: PNG, JPEG, OpenEXR.
- Non-blocking modal progress with **ESC to cancel**; also runs headless.
- **Non-destructive**: a temporary camera is created and removed, and all render
  settings are snapshotted and restored afterwards.

---

## Installation

1. Build the zip: `python render_automation/build.py`
2. Blender **4.4+**: `Edit ▸ Preferences ▸ Add-ons ▸ Install from Disk…` → pick
   `dist/render_automation-1.0.0.zip`, enable it.
3. 3D Viewport sidebar (**N**) → **Render** tab.

## Usage

1. Select your subject (or set the subject to Whole Scene).
2. Choose a **Mode** (Standard Views / Turntable / Active Camera).
3. Set output folder, resolution, format and engine.
4. Click **Render**.

Turntable frames are written as `basename_turntable_000.png` … — encode to video
with your tool of choice (e.g. `ffmpeg -i basename_turntable_%03d.png out.mp4`).

---

## Folder structure

```text
render_automation/
├── __init__.py
├── operators/      render_ops.py, job.py (shot-list pipeline)
├── panels/         main_panel.py
├── properties/     settings.py
├── preferences/    prefs.py
├── utils/
│   ├── camera.py   # bounds, framing, view directions, turntable
│   └── render.py   # engine/settings apply + snapshot/restore + render
├── tests/          test_headless.py
├── build.py
└── README.md
```

---

## Testing

```bash
blender --background --python render_automation/tests/test_headless.py
```

Renders standard views and a turntable with Workbench at 512px, and verifies the
temporary camera is removed and render settings restored.

---

## Known limitations

- **Video encoding is not built in** — turntables are image sequences (no ffmpeg
  dependency). A convenience encode step is planned.
- Auto-framing uses a bounding-box margin, not exact FOV fitting; very elongated
  subjects may need a manual camera (use *Active Camera* mode).
- EEVEE/Cycles in true headless (`--background`) rendering depends on your
  system's GPU/driver; **Workbench always works headlessly**.
- No automatic lighting/HDRI setup — pair with the **Scene Builder** add-on.

## Future improvements

- Optional ffmpeg turntable-to-MP4 encode.
- Wireframe / clay / AO override passes.
- Contact-shadow ground plane and HDRI presets.

## License

MIT — see the repository root.
