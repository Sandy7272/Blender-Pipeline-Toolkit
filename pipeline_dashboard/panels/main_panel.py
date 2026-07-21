"""Sidebar UI for the Pipeline Dashboard - overview + tool launcher."""

from __future__ import annotations

from bpy.types import Panel

from ..utils import integration

_CATEGORY = "Pipeline"


class _Base:
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = _CATEGORY


class PD_PT_overview(_Base, Panel):
    bl_idname = "PD_PT_overview"
    bl_label = "Pipeline Dashboard"

    def draw(self, context) -> None:
        layout = self.layout
        settings = context.scene.pipeline_dashboard

        installed = integration.installed_count()
        total = len(integration.TOOLS)
        layout.label(text=f"Toolkit: {installed}/{total} tools installed", icon="PACKAGE")

        box = layout.box()
        box.label(text="Scene Overview", icon="SCENE_DATA")
        if settings.stats_valid:
            grid = box.grid_flow(columns=2, even_columns=True)
            grid.label(text=f"Objects: {settings.stat_objects:,}")
            grid.label(text=f"Meshes: {settings.stat_meshes:,}")
            grid.label(text=f"Triangles: {settings.stat_triangles:,}")
            grid.label(text=f"Materials: {settings.stat_materials:,}")
        else:
            box.label(text="Press Refresh to compute.")
        box.operator("pipeline_dashboard.refresh_stats", icon="FILE_REFRESH")


class PD_PT_tools(_Base, Panel):
    bl_idname = "PD_PT_tools"
    bl_parent_id = "PD_PT_overview"
    bl_label = "Tools"

    def draw(self, context) -> None:
        layout = self.layout
        col = layout.column(align=True)
        for tool in integration.TOOLS:
            if integration.is_installed(tool):
                row = col.row(align=True)
                row.operator(tool.operator, text=tool.label, icon=tool.icon)
            else:
                row = col.row(align=True)
                row.enabled = False
                row.label(text=f"{tool.label} (not installed)", icon="X")
