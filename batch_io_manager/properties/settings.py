"""Scene level settings for the Batch I/O Manager."""

from __future__ import annotations

import bpy
from bpy.props import BoolProperty, EnumProperty, StringProperty
from bpy.types import PropertyGroup


class BIO_Settings(PropertyGroup):
    """Settings saved on ``Scene.batch_io_manager``."""

    # --- Import -------------------------------------------------------------
    import_folder: StringProperty(
        name="Import Folder", default="//", subtype="DIR_PATH"
    )
    recursive: BoolProperty(
        name="Recursive", description="Include sub-folders", default=False
    )
    imp_fbx: BoolProperty(name="FBX", default=True)
    imp_obj: BoolProperty(name="OBJ", default=True)
    imp_gltf: BoolProperty(name="glTF/GLB", default=True)
    imp_stl: BoolProperty(name="STL", default=True)
    imp_ply: BoolProperty(name="PLY", default=True)
    imp_usd: BoolProperty(name="USD", default=False)
    imp_abc: BoolProperty(name="Alembic", default=False)

    move_to_origin: BoolProperty(
        name="Move to Origin",
        description="Reset imported object locations to the world origin",
        default=False,
    )
    apply_transforms_on_import: BoolProperty(
        name="Apply Transforms",
        description="Apply location/rotation/scale on imported meshes",
        default=False,
    )
    auto_collection: BoolProperty(
        name="Collection per File",
        description="Place each file's objects into a collection named after it",
        default=True,
    )
    rename_to_filename: BoolProperty(
        name="Rename to Filename",
        description="Rename imported objects after the source file",
        default=False,
    )

    # --- Export -------------------------------------------------------------
    export_folder: StringProperty(
        name="Export Folder", default="//export/", subtype="DIR_PATH"
    )
    export_format: EnumProperty(
        name="Format",
        items=[
            ("GLB", "GLB", "glTF binary"),
            ("GLTF", "glTF", "glTF separate"),
            ("FBX", "FBX", "Autodesk FBX"),
            ("OBJ", "OBJ", "Wavefront OBJ"),
            ("USD", "USD", "Universal Scene Description"),
            ("STL", "STL", "STL"),
            ("PLY", "PLY", "PLY"),
        ],
        default="GLB",
    )
    export_scope: EnumProperty(
        name="Scope",
        items=[
            ("SELECTED", "Selected", "Only selected objects"),
            ("SCENE", "Whole Scene", "Every object in the scene"),
        ],
        default="SELECTED",
    )
    export_mode: EnumProperty(
        name="Mode",
        items=[
            ("COMBINED", "Single File", "Export everything into one file"),
            ("PER_OBJECT", "File per Object", "One file per object"),
        ],
        default="COMBINED",
    )
    export_basename: StringProperty(
        name="Base Name",
        description="File name for the combined export (blank = scene name)",
        default="",
    )

    # --- Reporting ----------------------------------------------------------
    write_report: BoolProperty(name="Write CSV Report", default=False)
    report_directory: StringProperty(
        name="Report Folder", default="//", subtype="DIR_PATH"
    )


def register() -> None:
    bpy.utils.register_class(BIO_Settings)
    bpy.types.Scene.batch_io_manager = bpy.props.PointerProperty(type=BIO_Settings)


def unregister() -> None:
    del bpy.types.Scene.batch_io_manager
    bpy.utils.unregister_class(BIO_Settings)
