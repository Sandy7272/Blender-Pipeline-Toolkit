"""Sidebar UI for the Scene Builder add-on."""

from __future__ import annotations

from bpy.types import Panel

_CATEGORY = "Scene"


class _Base:
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = _CATEGORY


class SB_PT_main(_Base, Panel):
    bl_idname = "SB_PT_main"
    bl_label = "Scene Builder"

    def draw(self, context) -> None:
        layout = self.layout
        settings = context.scene.scene_builder

        layout.prop(settings, "preset")
        layout.prop(settings, "light_strength")

        row = layout.row(align=True)
        row.scale_y = 1.4
        row.operator("scene_builder.build", icon="WORLD")
        row.operator("scene_builder.clear", icon="TRASH", text="")


class SB_PT_options(_Base, Panel):
    bl_idname = "SB_PT_options"
    bl_parent_id = "SB_PT_main"
    bl_label = "Options"

    def draw(self, context) -> None:
        layout = self.layout
        layout.use_property_split = True
        settings = context.scene.scene_builder

        col = layout.column()
        col.prop(settings, "include_camera")
        col.prop(settings, "include_ground")
        sub = col.column()
        sub.enabled = settings.include_ground
        sub.prop(settings, "ground_size")
        sub.prop(settings, "shadow_catcher")
        col.separator()
        col.prop(settings, "view_transform")
        col.prop(settings, "replace_existing")
