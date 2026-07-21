# Photogrammetry Cleanup

Turn raw scan meshes into usable assets: merge duplicate verts, delete floating
noise islands, fill holes, smooth, recalculate normals and decimate — in one pass.

Part of the [Blender Pipeline Toolkit](../README.md).

---

## Cleanup steps

| Step | What it does |
|------|--------------|
| **Merge by Distance** | Weld coincident vertices from overlapping scan passes |
| **Remove Small Islands** | Delete disconnected components below a face-count threshold (floating noise) |
| **Fill Holes** | Close boundary holes up to N sides |
| **Smooth** | Laplacian vertex smoothing (iterations + factor) |
| **Recalculate Normals** | Make normals consistent |
| **Decimate** | Collapse-decimate to a target ratio |

All mesh steps run on a single `bmesh` per object for efficiency; decimation is
applied as a modifier. A before/after triangle count is reported.

---

## Installation

1. Build the zip: `python photogrammetry_cleanup/build.py`
2. Blender **4.4+**: `Edit ▸ Preferences ▸ Add-ons ▸ Install from Disk…` → pick
   `dist/photogrammetry_cleanup-1.0.0.zip`, enable it.
3. 3D Viewport sidebar (**N**) → **Scan** tab.

## Usage

1. Select your scan mesh(es).
2. Toggle the cleanup steps and tune thresholds.
3. Click **Clean Scan**.

Typical scan workflow: Merge → Remove Islands → Fill Holes → (Smooth) → Normals
→ Decimate.

---

## Folder structure

```text
photogrammetry_cleanup/
├── __init__.py
├── operators/      clean_ops.py
├── panels/         main_panel.py
├── properties/     settings.py
├── preferences/    prefs.py
├── utils/
│   └── cleanup.py  # merge, island removal, hole fill, smooth, decimate
├── tests/          test_headless.py
├── build.py
└── README.md
```

---

## Testing

```bash
blender --background --python photogrammetry_cleanup/tests/test_headless.py
```

Unit-tests each primitive (merge, island removal, hole fill, decimate) and a full
operator run that removes a floating island and reduces triangle count.

---

## Known limitations

- Island removal is by **face count**; a physical-size threshold is a planned
  option (a large but low-poly floater could slip through, or vice-versa).
- `Fill Holes` closes simple boundary loops; complex concave holes may need
  manual work.
- Decimation is uniform **collapse**; feature-preserving/planar decimation and
  vertex-color/UV transfer are future work.
- Vertex colors from the scan are preserved by Blender's data, but the tool does
  not re-bake them onto a decimated mesh.

## Future improvements

- Size-based island filter and "keep largest N" mode.
- Vertex-color → texture bake after decimation.
- Non-blocking modal progress for very heavy scans.

## License

MIT — see the repository root.
