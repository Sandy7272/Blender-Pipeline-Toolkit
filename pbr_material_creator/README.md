# PBR Material Creator

Scan a folder of textures and automatically build correct **Principled BSDF**
materials — with the right color spaces, normal/bump wiring, AO multiply, and
glossiness-to-roughness conversion — then validate the sets for missing maps and
resolution issues.

Part of the [Blender Pipeline Toolkit](../README.md).

---

## Features

- **Auto-detects** map types from filenames (ambientCG, Poliigon, Quixel,
  Substance and generic naming), splitting on separators *and* camelCase.
- Groups textures into **material sets** by base name.
- Builds a physically-correct **Principled BSDF** graph:
  - Base Color / Emission → **sRGB**; all other maps → **Non-Color**
  - Normal → Normal Map node
  - Height → **Bump** node *or* material **Displacement** output (your choice)
  - AO → multiplied into Base Color
  - Glossiness → inverted into Roughness when no roughness map exists
  - Metallic, Specular, Opacity/Alpha
- **Validation**: missing recommended maps, non-power-of-two sizes, mixed
  resolutions within a set.
- Optional **assign to selected** objects.
- Skips materials that already exist (configurable).

### Detected map keywords

| Map | Keywords |
|-----|----------|
| Base Color | basecolor, albedo, diffuse, diff, color, col, base, alb |
| Metallic | metallic, metalness, metal, mtl, met |
| Roughness | roughness, rough, rgh |
| Glossiness | glossiness, gloss, gls |
| Normal | normal, nrm, norm, nor, nml (GL/DX suffixes ignored) |
| AO | occlusion, ao, occ |
| Height | height, displacement, disp, bump, bmp |
| Emission | emission, emissive, emit, glow |
| Opacity | opacity, alpha, transparency, mask |
| Specular | specular, spec, reflection, refl |

---

## Installation

1. Build the zip: `python pbr_material_creator/build.py`
2. Blender **4.4+**: `Edit ▸ Preferences ▸ Add-ons ▸ Install from Disk…` → pick
   `dist/pbr_material_creator-1.0.0.zip`, enable it.
3. 3D Viewport sidebar (**N**) → **PBR** tab.

## Usage

1. Set the **Texture Folder** (enable *Recursive* to include sub-folders).
2. Click **Validate** to preview detected sets and any warnings.
3. Choose the **Height Mode** (Bump / Displacement / Ignore).
4. Click **Create Materials**.
5. (Optional) With one set detected, enable **Assign to Selected** to apply it.

---

## Folder structure

```text
pbr_material_creator/
├── __init__.py
├── operators/      create.py, validate.py
├── panels/         main_panel.py
├── properties/     settings.py
├── preferences/    prefs.py
├── utils/
│   ├── naming.py         # filename tokenizer + map detection
│   ├── node_builder.py   # Principled BSDF graph construction
│   └── validation.py     # missing maps / resolution checks
├── tests/          test_headless.py
├── build.py
└── README.md
```

---

## Testing

```bash
blender --background --python pbr_material_creator/tests/test_headless.py
```

Covers filename classification, full-set material construction (node graph +
color spaces), validation warnings, and assign-to-selected.

---

## Known limitations

- Detection is filename-based; unconventional naming may need a rename first.
- Specular maps are wired to *Specular IOR Level*; interpret with care (many
  "specular" maps are reflectivity, not IOR).
- Alpha transparency display depends on your render engine; the add-on sets a
  sensible blend mode where the API version allows.
- One texture is chosen per map type per set (the first found); it does not pick
  the highest resolution among duplicates.

## Future improvements

- UIList to review/edit detected sets before creating.
- Highest-resolution and channel-packed (ORM) map support.
- Material preview thumbnails and a reusable material library.

## License

MIT — see the repository root.
