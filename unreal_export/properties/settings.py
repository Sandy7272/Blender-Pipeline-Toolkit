"""Scene level settings for the Unreal Export Toolkit."""

from __future__ import annotations

import bpy
from bpy.props import BoolProperty, EnumProperty, StringProperty
from bpy.types import PropertyGroup


class UE_Settings(PropertyGroup):
    """Settings saved on ``Scene.unreal_export``."""

    scope: EnumProperty(
        name="Scope",
        items=[
            ("SELECTED", "Selected", "Only selected objects"),
            ("SCENE", "Whole Scene", "Every object in the scene"),
        ],
        default="SELECTED",
    )

    # Preparation
    rename_convention: BoolProperty(
        name="Apply Naming (SM_/SK_)", default=True
    )
    apply_transforms: BoolProperty(
        name="Apply Rotation & Scale", default=True
    )
    generate_collision: BoolProperty(
        name="Generate UCX Collision", default=True
    )

    # Export
    export_format: EnumProperty(
        name="Format",
        items=[
            ("FBX", "FBX", "Autodesk FBX (recommended for UE)"),
            ("GLTF", "glTF (GLB)", "glTF binary"),
            ("USD", "USD", "Universal Scene Description"),
        ],
        default="FBX",
    )
    one_file_per_object: BoolProperty(name="File per Object", default=True)
    export_basename: StringProperty(name="Base Name", default="")
    export_folder: StringProperty(
        name="Export Folder", default="//unreal/", subtype="DIR_PATH"
    )
    write_import_json: BoolProperty(
        name="Write Import JSON", default=True
    )


def register() -> None:
    bpy.utils.register_class(UE_Settings)
    bpy.types.Scene.unreal_export = bpy.props.PointerProperty(type=UE_Settings)


def unregister() -> None:
    del bpy.types.Scene.unreal_export
    bpy.utils.unregister_class(UE_Settings)
