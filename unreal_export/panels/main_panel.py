"""Sidebar UI for the Unreal Export Toolkit add-on."""

from __future__ import annotations

from bpy.types import Panel

_CATEGORY = "Unreal"


class _Base:
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = _CATEGORY


class UE_PT_main(_Base, Panel):
    bl_idname = "UE_PT_main"
    bl_label = "Unreal Export Toolkit"

    def draw(self, context) -> None:
        layout = self.layout
        settings = context.scene.unreal_export
        layout.prop(settings, "scope", expand=True)

        box = layout.box()
        box.label(text="Prepare", icon="TOOL_SETTINGS")
        box.prop(settings, "rename_convention")
        box.prop(settings, "apply_transforms")
        box.prop(settings, "generate_collision")
        box.operator("unreal_export.prepare", icon="CHECKMARK")


class UE_PT_export(_Base, Panel):
    bl_idname = "UE_PT_export"
    bl_parent_id = "UE_PT_main"
    bl_label = "Export"

    def draw(self, context) -> None:
        layout = self.layout
        settings = context.scene.unreal_export
        col = layout.column()
        col.prop(settings, "export_format")
        col.prop(settings, "one_file_per_object")
        sub = col.row()
        sub.enabled = not settings.one_file_per_object
        sub.prop(settings, "export_basename")
        col.prop(settings, "export_folder")
        col.prop(settings, "write_import_json")

        row = layout.row()
        row.scale_y = 1.4
        row.operator("unreal_export.export", icon="EXPORT")
