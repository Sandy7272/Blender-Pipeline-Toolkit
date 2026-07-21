"""Format registry that abstracts Blender's per-version import/export operators.

Blender has migrated several importers/exporters to native C++ operators with
different names across versions (e.g. ``bpy.ops.wm.obj_import`` replaced
``bpy.ops.import_scene.obj``). This module tries the modern operator first and
falls back to the legacy one, and never raises out of a handler without logging.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Callable, Dict, List

import addon_utils
import bpy

from .logging_setup import get_logger

if TYPE_CHECKING:  # pragma: no cover - typing only
    from bpy.types import Object

_LOG = get_logger()

# Import format group -> file extensions it covers.
IMPORT_EXTENSIONS: Dict[str, List[str]] = {
    "FBX": [".fbx"],
    "OBJ": [".obj"],
    "GLTF": [".gltf", ".glb"],
    "STL": [".stl"],
    "PLY": [".ply"],
    "USD": [".usd", ".usdc", ".usda"],
    "ABC": [".abc"],
}

# Export format -> output extension.
EXPORT_EXTENSION: Dict[str, str] = {
    "FBX": ".fbx",
    "OBJ": ".obj",
    "GLB": ".glb",
    "GLTF": ".gltf",
    "STL": ".stl",
    "USD": ".usd",
    "PLY": ".ply",
}


def ensure_fbx_addon() -> bool:
    """Make sure the bundled FBX add-on is enabled. Returns success."""
    try:
        addon_utils.enable("io_scene_fbx", default_set=False, persistent=False)
        return True
    except Exception as exc:  # pragma: no cover - environment dependent
        _LOG.warning("Could not enable FBX add-on: %s", exc)
        return False


def _try_ops(candidates: List[Callable[[], set]]) -> set:
    """Call operator lambdas in order until one does not raise AttributeError."""
    last_error: Exception | None = None
    for func in candidates:
        try:
            return func()
        except AttributeError as exc:  # operator not present in this build
            last_error = exc
            continue
    if last_error is not None:
        raise last_error
    return {"CANCELLED"}


# --- Importers ----------------------------------------------------------------

def import_file(path: str, extension: str) -> None:
    """Import a single file. Raises on genuine import failure."""
    ext = extension.lower()
    if ext == ".obj":
        _try_ops([
            lambda: bpy.ops.wm.obj_import(filepath=path),
            lambda: bpy.ops.import_scene.obj(filepath=path),
        ])
    elif ext == ".ply":
        _try_ops([
            lambda: bpy.ops.wm.ply_import(filepath=path),
            lambda: bpy.ops.import_mesh.ply(filepath=path),
        ])
    elif ext == ".stl":
        _try_ops([
            lambda: bpy.ops.wm.stl_import(filepath=path),
            lambda: bpy.ops.import_mesh.stl(filepath=path),
        ])
    elif ext in (".gltf", ".glb"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".fbx":
        ensure_fbx_addon()
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext in (".usd", ".usdc", ".usda"):
        bpy.ops.wm.usd_import(filepath=path)
    elif ext == ".abc":
        bpy.ops.wm.alembic_import(filepath=path)
    else:
        raise ValueError(f"Unsupported import extension: {ext}")


# --- Exporters (operate on the current selection) -----------------------------

def export_file(path: str, fmt: str) -> None:
    """Export the current selection to ``path`` in ``fmt``."""
    if fmt == "OBJ":
        _try_ops([
            lambda: bpy.ops.wm.obj_export(filepath=path, export_selected_objects=True),
            lambda: bpy.ops.export_scene.obj(filepath=path, use_selection=True),
        ])
    elif fmt == "PLY":
        _try_ops([
            lambda: bpy.ops.wm.ply_export(filepath=path, export_selected_objects=True),
            lambda: bpy.ops.export_mesh.ply(filepath=path, use_selection=True),
        ])
    elif fmt == "STL":
        _try_ops([
            lambda: bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True),
            lambda: bpy.ops.export_mesh.stl(filepath=path, use_selection=True),
        ])
    elif fmt == "GLB":
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True)
    elif fmt == "GLTF":
        bpy.ops.export_scene.gltf(
            filepath=path, export_format="GLTF_SEPARATE", use_selection=True
        )
    elif fmt == "FBX":
        ensure_fbx_addon()
        bpy.ops.export_scene.fbx(filepath=path, use_selection=True)
    elif fmt == "USD":
        bpy.ops.wm.usd_export(filepath=path, selected_objects_only=True)
    else:
        raise ValueError(f"Unsupported export format: {fmt}")


def allowed_extensions(enabled_groups: List[str]) -> set:
    """Return the set of file extensions for the enabled import groups."""
    extensions: set = set()
    for group in enabled_groups:
        extensions.update(IMPORT_EXTENSIONS.get(group, []))
    return extensions
