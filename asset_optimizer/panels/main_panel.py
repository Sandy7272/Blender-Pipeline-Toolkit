"""Sidebar (N-panel) UI for the Asset Optimizer.

The layout mirrors Blender's own tool panels: a compact header with the primary
actions, then collapsible sub-panels grouping the individual options.
"""

from __future__ import annotations

from bpy.types import Panel

_CATEGORY = "Optimize"
_GRADE_ICONS = {
    "A": "CHECKMARK",
    "B": "CHECKMARK",
    "C": "INFO",
    "D": "ERROR",
    "F": "CANCEL",
}


class _AOPanelBase:
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = _CATEGORY


class AO_PT_main(_AOPanelBase, Panel):
    bl_idname = "AO_PT_main"
    bl_label = "Asset Optimizer"

    def draw(self, context) -> None:
        layout = self.layout
        settings = context.scene.asset_optimizer

        col = layout.column(align=True)
        col.prop(settings, "scope", expand=True)
        col.separator()
        col.prop(settings, "target")

        row = layout.row(align=True)
        row.scale_y = 1.3
        row.operator("asset_optimizer.analyze", icon="VIEWZOOM")
        row.operator("asset_optimizer.optimize", icon="SHADERFX")

        if settings.last_score >= 0:
            self._draw_results(layout, settings)

    @staticmethod
    def _draw_results(layout, settings) -> None:
        box = layout.box()
        icon = _GRADE_ICONS.get(settings.last_grade, "DOT")
        row = box.row()
        row.label(
            text=f"Score: {settings.last_score}/100  ({settings.last_grade})",
            icon=icon,
        )
        if settings.last_summary:
            box.label(text=settings.last_summary, icon="MESH_DATA")
        if settings.last_suggestions:
            sub = box.column(align=True)
            for line in settings.last_suggestions.split("\n"):
                sub.label(text="- " + line)


class AO_PT_mesh(_AOPanelBase, Panel):
    bl_idname = "AO_PT_mesh"
    bl_parent_id = "AO_PT_main"
    bl_label = "Mesh Cleanup"
    bl_options = {"DEFAULT_CLOSED"}

    def draw(self, context) -> None:
        layout = self.layout
        layout.use_property_split = True
        settings = context.scene.asset_optimizer

        col = layout.column()
        col.prop(settings, "merge_by_distance")
        sub = col.column()
        sub.enabled = settings.merge_by_distance
        sub.prop(settings, "merge_threshold")

        col.prop(settings, "delete_loose")
        col.prop(settings, "recalc_normals")
        col.prop(settings, "triangulate")

        col.prop(settings, "dissolve_degenerate")
        sub = col.column()
        sub.enabled = settings.dissolve_degenerate
        sub.prop(settings, "degenerate_threshold")


class AO_PT_objects(_AOPanelBase, Panel):
    bl_idname = "AO_PT_objects"
    bl_parent_id = "AO_PT_main"
    bl_label = "Objects & Materials"
    bl_options = {"DEFAULT_CLOSED"}

    def draw(self, context) -> None:
        layout = self.layout
        settings = context.scene.asset_optimizer

        col = layout.column(align=True)
        col.prop(settings, "delete_hidden", icon="HIDE_ON")
        col.prop(settings, "delete_empties", icon="EMPTY_AXIS")
        col.prop(settings, "delete_cameras", icon="CAMERA_DATA")
        col.prop(settings, "delete_lights", icon="LIGHT_DATA")
        layout.separator()
        layout.prop(settings, "merge_duplicate_materials", icon="MATERIAL")


class AO_PT_transforms(_AOPanelBase, Panel):
    bl_idname = "AO_PT_transforms"
    bl_parent_id = "AO_PT_main"
    bl_label = "Transforms & Modifiers"
    bl_options = {"DEFAULT_CLOSED"}

    def draw(self, context) -> None:
        layout = self.layout
        settings = context.scene.asset_optimizer

        row = layout.row(align=True)
        row.prop(settings, "apply_location", toggle=True)
        row.prop(settings, "apply_rotation", toggle=True)
        row.prop(settings, "apply_scale", toggle=True)
        layout.prop(settings, "apply_modifiers", icon="MODIFIER")


class AO_PT_report(_AOPanelBase, Panel):
    bl_idname = "AO_PT_report"
    bl_parent_id = "AO_PT_main"
    bl_label = "Reporting"
    bl_options = {"DEFAULT_CLOSED"}

    def draw_header(self, context) -> None:
        settings = context.scene.asset_optimizer
        self.layout.prop(settings, "write_report", text="")

    def draw(self, context) -> None:
        layout = self.layout
        layout.use_property_split = True
        settings = context.scene.asset_optimizer

        col = layout.column()
        col.enabled = settings.write_report
        col.prop(settings, "report_format")
        col.prop(settings, "report_directory")
