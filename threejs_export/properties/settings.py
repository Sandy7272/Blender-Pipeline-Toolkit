"""Scene level settings for the Three.js Export Toolkit."""

from __future__ import annotations

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty, StringProperty
from bpy.types import PropertyGroup


class T3_Settings(PropertyGroup):
    """Settings saved on ``Scene.threejs_export``."""

    scope: EnumProperty(
        name="Scope",
        items=[
            ("SELECTED", "Selected", "Only selected objects"),
            ("SCENE", "Whole Scene", "Every object in the scene"),
        ],
        default="SCENE",
    )
    export_folder: StringProperty(
        name="Export Folder", default="//web/", subtype="DIR_PATH"
    )
    base_name: StringProperty(name="Base Name", default="")

    apply_modifiers: BoolProperty(name="Apply Modifiers", default=True)
    y_up: BoolProperty(
        name="Y-Up",
        description="Convert to Y-up (Three.js convention)",
        default=True,
    )
    use_draco: BoolProperty(
        name="Draco Compression",
        description="Compress mesh geometry with Draco",
        default=True,
    )
    draco_level: IntProperty(
        name="Draco Level", default=6, min=0, max=10
    )

    generate_viewer: BoolProperty(name="Generate HTML Viewer", default=True)
    generate_readme: BoolProperty(name="Generate README", default=True)


def register() -> None:
    bpy.utils.register_class(T3_Settings)
    bpy.types.Scene.threejs_export = bpy.props.PointerProperty(type=T3_Settings)


def unregister() -> None:
    del bpy.types.Scene.threejs_export
    bpy.utils.unregister_class(T3_Settings)
