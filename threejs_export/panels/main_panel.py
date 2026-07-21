"""Sidebar UI for the Three.js Export Toolkit add-on."""

from __future__ import annotations

from bpy.types import Panel

_CATEGORY = "Three.js"


class _Base:
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = _CATEGORY


class T3_PT_main(_Base, Panel):
    bl_idname = "T3_PT_main"
    bl_label = "Three.js Export"

    def draw(self, context) -> None:
        layout = self.layout
        settings = context.scene.threejs_export

        layout.prop(settings, "scope", expand=True)
        layout.prop(settings, "export_folder")
        layout.prop(settings, "base_name")

        box = layout.box()
        box.label(text="Optimization", icon="EXPORT")
        box.prop(settings, "apply_modifiers")
        box.prop(settings, "y_up")
        box.prop(settings, "use_draco")
        sub = box.row()
        sub.enabled = settings.use_draco
        sub.prop(settings, "draco_level")

        box = layout.box()
        box.label(text="Deliverables", icon="FILE_SCRIPT")
        box.prop(settings, "generate_viewer")
        box.prop(settings, "generate_readme")

        row = layout.row()
        row.scale_y = 1.4
        row.operator("threejs_export.export", icon="WORLD_DATA")
