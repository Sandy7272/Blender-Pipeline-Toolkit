"""Web-optimized glTF/GLB export via Blender's bundled glTF exporter."""

from __future__ import annotations

import bpy

from .logging_setup import get_logger

_LOG = get_logger()


def export_web(path: str, settings, use_selection: bool) -> None:
    """Export a GLB tuned for the web (Y-up, optional Draco compression)."""
    kwargs = dict(
        filepath=path,
        export_format="GLB",
        use_selection=use_selection,
        export_apply=settings.apply_modifiers,
        export_yup=settings.y_up,
    )
    if settings.use_draco:
        kwargs.update(
            export_draco_mesh_compression_enable=True,
            export_draco_mesh_compression_level=settings.draco_level,
        )
    _LOG.info("Exporting GLB (draco=%s) -> %s", settings.use_draco, path)
    bpy.ops.export_scene.gltf(**kwargs)
