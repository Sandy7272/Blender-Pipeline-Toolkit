"""Sidebar UI for the Photogrammetry Cleanup add-on."""

from __future__ import annotations

from bpy.types import Panel

_CATEGORY = "Scan"


class _Base:
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = _CATEGORY


class PC_PT_main(_Base, Panel):
    bl_idname = "PC_PT_main"
    bl_label = "Photogrammetry Cleanup"

    def draw(self, context) -> None:
        layout = self.layout
        settings = context.scene.photogrammetry_cleanup
        layout.prop(settings, "scope", expand=True)

        row = layout.row()
        row.scale_y = 1.4
        row.operator("photogrammetry_cleanup.clean", icon="MOD_REMESH")

        if settings.last_summary:
            layout.box().label(text=settings.last_summary, icon="INFO")


class PC_PT_steps(_Base, Panel):
    bl_idname = "PC_PT_steps"
    bl_parent_id = "PC_PT_main"
    bl_label = "Cleanup Steps"

    def draw(self, context) -> None:
        layout = self.layout
        settings = context.scene.photogrammetry_cleanup

        col = layout.column()
        col.prop(settings, "merge")
        sub = col.column()
        sub.enabled = settings.merge
        sub.prop(settings, "merge_distance")

        col.prop(settings, "remove_islands")
        sub = col.column()
        sub.enabled = settings.remove_islands
        sub.prop(settings, "min_island_faces")

        col.prop(settings, "fill_holes")
        sub = col.column()
        sub.enabled = settings.fill_holes
        sub.prop(settings, "hole_max_sides")

        col.prop(settings, "smooth")
        sub = col.column(align=True)
        sub.enabled = settings.smooth
        sub.prop(settings, "smooth_iterations")
        sub.prop(settings, "smooth_factor")

        col.prop(settings, "recalc_normals")

        col.prop(settings, "decimate")
        sub = col.column()
        sub.enabled = settings.decimate
        sub.prop(settings, "decimate_ratio", slider=True)
