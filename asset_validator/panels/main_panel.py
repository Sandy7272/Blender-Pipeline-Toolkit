"""Sidebar UI for the Asset Validator."""

from __future__ import annotations

from bpy.types import Panel

_CATEGORY = "Validate"


class _Base:
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = _CATEGORY


class AV_PT_main(_Base, Panel):
    bl_idname = "AV_PT_main"
    bl_label = "Asset Validator"

    def draw(self, context) -> None:
        layout = self.layout
        settings = context.scene.asset_validator

        layout.prop(settings, "scope", expand=True)

        row = layout.row(align=True)
        row.scale_y = 1.3
        row.operator("asset_validator.validate", icon="CHECKMARK")
        row.operator("asset_validator.autofix", icon="TOOL_SETTINGS")

        if settings.has_result:
            box = layout.box()
            row = box.row(align=True)
            row.label(text=str(settings.last_errors), icon="ERROR")
            row.label(text=str(settings.last_warnings), icon="INFO")
            row.label(text=str(settings.last_infos), icon="DOT")
            if settings.last_report:
                col = box.column(align=True)
                for line in settings.last_report.split("\n"):
                    col.label(text=line)


class AV_PT_checks(_Base, Panel):
    bl_idname = "AV_PT_checks"
    bl_parent_id = "AV_PT_main"
    bl_label = "Checks"

    def draw(self, context) -> None:
        layout = self.layout
        settings = context.scene.asset_validator
        col = layout.column(align=True)
        for prop in (
            "chk_scale", "chk_uvs", "chk_materials", "chk_ngons",
            "chk_naming", "chk_non_manifold", "chk_loose",
            "chk_zero_area", "chk_inverted_normals", "chk_poly_budget",
        ):
            col.prop(settings, prop)
        sub = layout.row()
        sub.enabled = settings.chk_poly_budget
        sub.prop(settings, "poly_budget")


class AV_PT_autofix(_Base, Panel):
    bl_idname = "AV_PT_autofix"
    bl_parent_id = "AV_PT_main"
    bl_label = "Auto-Fix"
    bl_options = {"DEFAULT_CLOSED"}

    def draw(self, context) -> None:
        layout = self.layout
        settings = context.scene.asset_validator
        col = layout.column(align=True)
        col.prop(settings, "fix_scale")
        col.prop(settings, "fix_normals")
        col.prop(settings, "fix_loose")


class AV_PT_report(_Base, Panel):
    bl_idname = "AV_PT_report"
    bl_parent_id = "AV_PT_main"
    bl_label = "Reporting"
    bl_options = {"DEFAULT_CLOSED"}

    def draw_header(self, context) -> None:
        self.layout.prop(context.scene.asset_validator, "write_report", text="")

    def draw(self, context) -> None:
        settings = context.scene.asset_validator
        col = self.layout.column()
        col.enabled = settings.write_report
        col.prop(settings, "report_format")
        col.prop(settings, "report_directory")
