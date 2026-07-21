"""Sidebar UI for the PBR Material Creator."""

from __future__ import annotations

from bpy.types import Panel

_CATEGORY = "PBR"


class PBR_PT_main(Panel):
    bl_idname = "PBR_PT_main"
    bl_label = "PBR Material Creator"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = _CATEGORY

    def draw(self, context) -> None:
        layout = self.layout
        settings = context.scene.pbr_material_creator

        col = layout.column()
        col.prop(settings, "texture_folder")
        col.prop(settings, "recursive")

        layout.prop(settings, "displacement_mode")

        col = layout.column(align=True)
        col.prop(settings, "skip_existing")
        col.prop(settings, "assign_to_selected")

        row = layout.row(align=True)
        row.scale_y = 1.3
        row.operator("pbr_material_creator.validate", icon="VIEWZOOM")
        row.operator("pbr_material_creator.create", icon="MATERIAL")

        if settings.last_summary:
            box = layout.box()
            box.label(text=settings.last_summary, icon="INFO")
            if settings.last_warnings:
                sub = box.column(align=True)
                for line in settings.last_warnings.split("\n"):
                    sub.label(text="! " + line, icon="ERROR")


def _classes():
    return (PBR_PT_main,)
