"""Pipeline Dashboard operators."""

from __future__ import annotations

import bpy
from bpy.types import Operator

from ..utils import integration
from ..utils.logging_setup import get_logger

_LOG = get_logger()


class PD_OT_refresh_stats(Operator):
    """Refresh the scene overview statistics"""

    bl_idname = "pipeline_dashboard.refresh_stats"
    bl_label = "Refresh Stats"
    bl_options = {"REGISTER"}

    def execute(self, context):
        settings = context.scene.pipeline_dashboard
        stats = integration.gather_scene_stats(context.scene)
        settings.stat_objects = stats["objects"]
        settings.stat_meshes = stats["meshes"]
        settings.stat_triangles = stats["triangles"]
        settings.stat_materials = stats["materials"]
        settings.stats_valid = True
        _LOG.info("Dashboard stats: %s", stats)
        self.report({"INFO"}, f"{stats['objects']} objects, {stats['triangles']:,} tris")
        return {"FINISHED"}


class PD_OT_open_docs(Operator):
    """Open the toolkit repository/documentation folder note"""

    bl_idname = "pipeline_dashboard.about"
    bl_label = "About Toolkit"
    bl_options = {"REGISTER"}

    def execute(self, context):
        count = integration.installed_count()
        self.report(
            {"INFO"},
            f"Blender Pipeline Toolkit - {count}/{len(integration.TOOLS)} tools installed",
        )
        return {"FINISHED"}
