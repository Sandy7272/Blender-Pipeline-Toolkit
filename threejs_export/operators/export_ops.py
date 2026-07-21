"""Three.js web export operator."""

from __future__ import annotations

import os

import bpy
from bpy.types import Operator

from ..utils import gltf_export, viewer
from ..utils.logging_setup import get_logger

_LOG = get_logger()


class T3_OT_export(Operator):
    """Export a web-optimized GLB and (optionally) a Three.js viewer"""

    bl_idname = "threejs_export.export"
    bl_label = "Export for Web"
    bl_description = "Export GLB (Y-up, optional Draco) plus an HTML viewer"
    bl_options = {"REGISTER"}

    @classmethod
    def poll(cls, context) -> bool:
        return context.scene is not None and len(context.scene.objects) > 0

    def execute(self, context):
        settings = context.scene.threejs_export
        folder = bpy.path.abspath(settings.export_folder)
        try:
            os.makedirs(folder, exist_ok=True)
        except OSError as exc:
            self.report({"ERROR"}, f"Cannot create folder: {exc}")
            return {"CANCELLED"}

        base = settings.base_name or (context.scene.name or "model")
        glb_name = f"{base}.glb"
        glb_path = os.path.join(folder, glb_name)
        use_selection = settings.scope == "SELECTED"

        if use_selection and not context.selected_objects:
            self.report({"WARNING"}, "Nothing selected to export.")
            return {"CANCELLED"}

        try:
            gltf_export.export_web(glb_path, settings, use_selection)
        except Exception as exc:  # pragma: no cover - defensive
            _LOG.exception("GLB export failed")
            self.report({"ERROR"}, f"Export failed: {exc}")
            return {"CANCELLED"}

        made = ["GLB"]
        if settings.generate_viewer:
            viewer.write_viewer(os.path.join(folder, "viewer.html"), glb_name, base)
            made.append("viewer.html")
        if settings.generate_readme:
            viewer.write_readme(folder, glb_name)
            made.append("README.md")

        self.report({"INFO"}, f"Exported {', '.join(made)} to {folder}")
        return {"FINISHED"}
