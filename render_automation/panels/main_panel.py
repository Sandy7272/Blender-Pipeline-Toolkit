"""Sidebar UI for the Render Automation add-on."""

from __future__ import annotations

from bpy.types import Panel

_CATEGORY = "Render"


class _Base:
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = _CATEGORY


class RA_PT_main(_Base, Panel):
    bl_idname = "RA_PT_main"
    bl_label = "Render Automation"

    def draw(self, context) -> None:
        layout = self.layout
        settings = context.scene.render_automation

        layout.prop(settings, "scope", expand=True)
        layout.prop(settings, "mode")

        if settings.mode == "ANGLES":
            box = layout.box()
            box.label(text="Views", icon="CAMERA_DATA")
            grid = box.grid_flow(columns=2, even_columns=True)
            for prop in (
                "view_front", "view_back", "view_right", "view_left",
                "view_top", "view_bottom", "view_perspective",
            ):
                grid.prop(settings, prop)
        elif settings.mode == "TURNTABLE":
            layout.prop(settings, "turntable_frames")

        row = layout.row()
        row.scale_y = 1.4
        row.operator("render_automation.render", icon="RENDER_STILL")


class RA_PT_output(_Base, Panel):
    bl_idname = "RA_PT_output"
    bl_parent_id = "RA_PT_main"
    bl_label = "Output"

    def draw(self, context) -> None:
        layout = self.layout
        layout.use_property_split = True
        settings = context.scene.render_automation
        col = layout.column()
        col.prop(settings, "resolution")
        col.prop(settings, "file_format")
        col.prop(settings, "transparent")
        col.prop(settings, "output_folder")
        col.prop(settings, "base_name")


class RA_PT_engine(_Base, Panel):
    bl_idname = "RA_PT_engine"
    bl_parent_id = "RA_PT_main"
    bl_label = "Engine"
    bl_options = {"DEFAULT_CLOSED"}

    def draw(self, context) -> None:
        layout = self.layout
        layout.use_property_split = True
        settings = context.scene.render_automation
        col = layout.column()
        col.prop(settings, "engine")
        sub = col.column()
        sub.enabled = settings.engine != "WORKBENCH"
        sub.prop(settings, "samples")
