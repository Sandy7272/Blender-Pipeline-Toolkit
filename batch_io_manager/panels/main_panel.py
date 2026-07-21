"""Sidebar UI for the Batch I/O Manager (separate Import and Export panels)."""

from __future__ import annotations

from bpy.types import Panel

_CATEGORY = "Batch I/O"


class _Base:
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = _CATEGORY


class BIO_PT_import(_Base, Panel):
    bl_idname = "BIO_PT_import"
    bl_label = "Batch Import"

    def draw(self, context) -> None:
        layout = self.layout
        settings = context.scene.batch_io_manager

        layout.prop(settings, "import_folder")
        layout.prop(settings, "recursive")

        box = layout.box()
        box.label(text="Formats", icon="FILE_3D")
        grid = box.grid_flow(columns=2, even_columns=True)
        for prop in ("imp_fbx", "imp_obj", "imp_gltf", "imp_stl", "imp_ply", "imp_usd", "imp_abc"):
            grid.prop(settings, prop)

        box = layout.box()
        box.label(text="Post-Process", icon="MODIFIER")
        box.prop(settings, "move_to_origin")
        box.prop(settings, "apply_transforms_on_import")
        box.prop(settings, "auto_collection")
        box.prop(settings, "rename_to_filename")

        row = layout.row()
        row.scale_y = 1.4
        row.operator("batch_io_manager.import_batch", icon="IMPORT")


class BIO_PT_export(_Base, Panel):
    bl_idname = "BIO_PT_export"
    bl_label = "Batch Export"

    def draw(self, context) -> None:
        layout = self.layout
        settings = context.scene.batch_io_manager

        layout.prop(settings, "export_folder")
        layout.prop(settings, "export_format")
        layout.prop(settings, "export_scope", expand=True)
        layout.prop(settings, "export_mode")
        sub = layout.row()
        sub.enabled = settings.export_mode == "COMBINED"
        sub.prop(settings, "export_basename")

        row = layout.row()
        row.scale_y = 1.4
        row.operator("batch_io_manager.export_batch", icon="EXPORT")


class BIO_PT_report(_Base, Panel):
    bl_idname = "BIO_PT_report"
    bl_label = "Reporting"
    bl_options = {"DEFAULT_CLOSED"}

    def draw_header(self, context) -> None:
        self.layout.prop(context.scene.batch_io_manager, "write_report", text="")

    def draw(self, context) -> None:
        settings = context.scene.batch_io_manager
        col = self.layout.column()
        col.enabled = settings.write_report
        col.prop(settings, "report_directory")
