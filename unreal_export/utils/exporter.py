"""Unreal-friendly exporters and import-settings JSON generation."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import bpy

from .logging_setup import get_logger

if TYPE_CHECKING:  # pragma: no cover - typing only
    pass

_LOG = get_logger()

EXTENSION = {"FBX": ".fbx", "GLTF": ".glb", "USD": ".usd"}


def export_selection(path: str, fmt: str) -> None:
    """Export the current selection with Unreal-friendly settings."""
    if fmt == "FBX":
        import addon_utils

        try:
            addon_utils.enable("io_scene_fbx", default_set=False, persistent=False)
        except Exception as exc:  # pragma: no cover - environment dependent
            _LOG.warning("Could not enable FBX add-on: %s", exc)
        bpy.ops.export_scene.fbx(
            filepath=path,
            use_selection=True,
            apply_unit_scale=True,
            apply_scale_options="FBX_SCALE_NONE",
            bake_space_transform=True,   # critical for correct UE orientation
            mesh_smooth_type="FACE",
            use_mesh_modifiers=True,
            add_leaf_bones=False,
            primary_bone_axis="Y",
            secondary_bone_axis="X",
            path_mode="COPY",
            embed_textures=False,
        )
    elif fmt == "GLTF":
        bpy.ops.export_scene.gltf(
            filepath=path, export_format="GLB", use_selection=True,
            export_yup=True,
        )
    elif fmt == "USD":
        bpy.ops.wm.usd_export(filepath=path, selected_objects_only=True)
    else:
        raise ValueError(f"Unsupported format: {fmt}")


def write_import_json(path: str, fmt: str, has_collision: bool) -> None:
    """Write a recommended Unreal import-settings JSON next to the asset."""
    settings = {
        "asset": path,
        "format": fmt,
        "recommended_import_settings": {
            "import_uniform_scale": 1.0,
            "combine_meshes": False,
            "generate_missing_collision": not has_collision,
            "one_convex_hull_per_ucx": True,
            "auto_generate_collision": False,
            "import_materials": True,
            "import_textures": True,
            "generate_lightmap_uvs": True,
            "normal_import_method": "ImportNormals",
            "convert_scene_unit": True,
        },
        "notes": [
            "UCX_ meshes are imported as collision automatically.",
            "bake_space_transform was applied so no rotation fix is needed in UE.",
        ],
    }
    with open(path.rsplit(".", 1)[0] + "_import.json", "w", encoding="utf-8") as handle:
        json.dump(settings, handle, indent=2)
    _LOG.info("Wrote import settings JSON for %s", path)
