# Unreal Export Toolkit

Prepare Blender assets for Unreal Engine 5 and export them with the right
settings — naming conventions, applied transforms, **UCX convex collision** and a
recommended import-settings JSON.

Part of the [Blender Pipeline Toolkit](../README.md).

---

## Features

**Prepare**
- **Naming**: applies UE prefixes (`SM_` static, `SK_` skeletal, `CAM_`, `LGT_`)
  idempotently — re-running never stacks prefixes.
- **Apply rotation & scale** so the mesh imports clean.
- **UCX collision**: generates a convex-hull `UCX_<MeshName>_00` object that
  Unreal imports automatically as collision.

**Export**
- **FBX** (recommended) with `bake_space_transform`, face smoothing, no leaf
  bones — so orientation and scale are correct in UE with no fixes.
- **glTF (GLB)** with Y-up, or **USD**.
- One file per object (mesh + its UCX together) or a single combined file.
- Optional **import-settings JSON** describing recommended UE import options.

---

## Installation

1. Build the zip: `python unreal_export/build.py`
2. Blender **4.4+**: `Edit ▸ Preferences ▸ Add-ons ▸ Install from Disk…` → pick
   `dist/unreal_export-1.0.0.zip`, enable it.
3. 3D Viewport sidebar (**N**) → **Unreal** tab.

## Usage

1. Select your meshes.
2. In **Prepare**, toggle naming / transforms / collision → **Prepare for Unreal**.
3. In **Export**, choose format and folder → **Export to Unreal**.
4. In UE5, import the FBX — the `UCX_` mesh becomes collision automatically.

---

## Folder structure

```text
unreal_export/
├── __init__.py
├── operators/      prep_ops.py (prepare + export)
├── panels/         main_panel.py
├── properties/     settings.py
├── preferences/    prefs.py
├── utils/
│   ├── naming.py       # UE prefix conventions
│   ├── collision.py    # UCX convex-hull generation
│   └── exporter.py     # UE-friendly FBX/glTF/USD + import JSON
├── tests/          test_headless.py
├── build.py
└── README.md
```

---

## Testing

```bash
blender --background --python unreal_export/tests/test_headless.py
```

Covers idempotent naming, transform application, UCX convex-hull generation, and
FBX export + import-JSON writing.

---

## Known limitations

- Collision is a **single convex hull** per mesh; complex concave collision
  (multiple UCX hulls / decomposition) is a planned addition.
- Skeletal-mesh export uses sensible defaults but is not deeply tuned for complex
  rigs (bone axes are set to Y-primary / X-secondary).
- The import JSON is **advisory** — Unreal's Python/Interchange API is needed to
  apply it automatically inside the editor.

## Future improvements

- Convex decomposition for concave collision.
- Socket empties (`SOCKET_`) creation.
- LOD group export and Nanite-friendly presets.

## License

MIT — see the repository root.
