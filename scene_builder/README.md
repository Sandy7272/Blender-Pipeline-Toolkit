# Scene Builder

One-click lighting, world and camera setups — fully procedural, no external
HDRIs or asset packs required, so every preset works in any Blender install.

Part of the [Blender Pipeline Toolkit](../README.md).

---

## Presets

| Preset | Setup |
|--------|-------|
| **Studio (3-Point)** | Key + fill + rim area lights, dark neutral world |
| **Product** | Soft key + fill softboxes, bright even world |
| **Outdoor Sun** | Sun lamp at a natural elevation, blue-ish sky world |
| **Overcast** | Large soft dome-style area lights, grey world |
| **Night** | Dim cool key with warm/cool rim accents, near-black world |

Each build also (optionally) adds a **ground plane** (with optional Cycles
shadow-catcher) and a **camera** aimed at your selection, and sets the
**view transform** (AgX / Filmic / Standard).

Everything is created inside a dedicated **`SceneBuilder` collection**, so one
click on **Clear Build** removes it all cleanly.

---

## Installation

1. Build the zip: `python scene_builder/build.py`
2. Blender **4.4+**: `Edit ▸ Preferences ▸ Add-ons ▸ Install from Disk…` → pick
   `dist/scene_builder-1.0.0.zip`, enable it.
3. 3D Viewport sidebar (**N**) → **Scene** tab.

## Usage

1. Select the object(s) you want lit (used to center the rig and camera).
2. Pick a **Preset** and adjust **Light Strength**.
3. Click **Build Scene**. Use the trash button to **Clear Build**.

Lights auto-aim at your selection's bounding-box center; with nothing selected
they aim at the world origin.

---

## Folder structure

```text
scene_builder/
├── __init__.py
├── operators/      build_ops.py (build + clear)
├── panels/         main_panel.py
├── properties/     settings.py
├── preferences/    prefs.py
├── utils/
│   └── builders.py # preset builders, lights, world, ground, camera
├── tests/          test_headless.py
├── build.py
└── README.md
```

---

## Testing

```bash
blender --background --python scene_builder/tests/test_headless.py
```

Builds each preset and verifies lights/camera/ground/world are created, that
Replace keeps counts stable, and that Clear removes everything.

---

## Known limitations

- Presets are **procedural lighting rigs**, not HDRI-based environments
  (themed scenes like "cyberpunk" or "forest" need image/asset libraries, which
  this add-on deliberately does not bundle).
- Clear removes the `SceneBuilder` collection's objects; the created **World**
  data-block is left in place (rebuild overwrites it).
- Shadow-catcher is a **Cycles** feature; it is set only where the API exposes it.

## Future improvements

- HDRI slot with a user-supplied folder.
- Backdrop sweep (curved wall) mesh for product shots.
- Save/load custom light-rig presets.

## License

MIT — see the repository root.
