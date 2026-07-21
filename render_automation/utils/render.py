"""Render settings application, snapshot/restore, and single-frame rendering."""

from __future__ import annotations

from typing import TYPE_CHECKING, Dict

import bpy

from .logging_setup import get_logger

if TYPE_CHECKING:  # pragma: no cover - typing only
    from bpy.types import Scene

_LOG = get_logger()

RESOLUTION_PRESETS = {
    "512": 512,
    "1024": 1024,
    "2048": 2048,
    "4096": 4096,
}

FORMAT_EXTENSION = {
    "PNG": ".png",
    "JPEG": ".jpg",
    "OPEN_EXR": ".exr",
}

# Map our engine enum to Blender's engine identifiers, resolved defensively
# because EEVEE's identifier changed across versions.
def resolve_engine(choice: str) -> str:
    if choice == "WORKBENCH":
        return "BLENDER_WORKBENCH"
    if choice == "CYCLES":
        return "CYCLES"
    # EEVEE: try the modern id first, then legacy.
    try:
        engines = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
    except Exception:  # pragma: no cover - defensive
        engines = []
    for candidate in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        if candidate in engines:
            return candidate
    return "BLENDER_EEVEE"


def snapshot(scene: "Scene") -> Dict:
    """Capture render-relevant scene state so it can be restored later."""
    render = scene.render
    data = {
        "engine": render.engine,
        "resolution_x": render.resolution_x,
        "resolution_y": render.resolution_y,
        "resolution_percentage": render.resolution_percentage,
        "filepath": render.filepath,
        "film_transparent": render.film_transparent,
        "file_format": render.image_settings.file_format,
        "camera": scene.camera,
    }
    return data


def restore(scene: "Scene", data: Dict) -> None:
    """Restore state captured by :func:`snapshot`."""
    render = scene.render
    render.engine = data["engine"]
    render.resolution_x = data["resolution_x"]
    render.resolution_y = data["resolution_y"]
    render.resolution_percentage = data["resolution_percentage"]
    render.filepath = data["filepath"]
    render.film_transparent = data["film_transparent"]
    render.image_settings.file_format = data["file_format"]
    scene.camera = data["camera"]


def apply_settings(scene: "Scene", settings) -> None:
    """Apply the add-on's render settings to ``scene``."""
    render = scene.render
    render.engine = resolve_engine(settings.engine)
    resolution = RESOLUTION_PRESETS.get(settings.resolution, 1024)
    render.resolution_x = resolution
    render.resolution_y = resolution
    render.resolution_percentage = 100
    render.film_transparent = settings.transparent
    render.image_settings.file_format = settings.file_format
    render.use_file_extension = True

    # Samples, where the active engine supports them.
    if settings.engine == "CYCLES" and hasattr(scene, "cycles"):
        scene.cycles.samples = settings.samples
    elif settings.engine == "EEVEE" and hasattr(scene, "eevee"):
        if hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = settings.samples


def render_still(scene: "Scene", filepath: str) -> None:
    """Render a single still to ``filepath`` (extension added automatically)."""
    scene.render.filepath = filepath
    bpy.ops.render.render(write_still=True)
