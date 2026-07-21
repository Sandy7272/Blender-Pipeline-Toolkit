"""Scene level settings for the PBR Material Creator."""

from __future__ import annotations

import bpy
from bpy.props import BoolProperty, EnumProperty, StringProperty
from bpy.types import PropertyGroup


class PBR_Settings(PropertyGroup):
    """User configurable settings, saved on ``Scene.pbr_material_creator``."""

    texture_folder: StringProperty(
        name="Texture Folder",
        description="Folder to scan for PBR texture sets",
        default="//",
        subtype="DIR_PATH",
    )
    recursive: BoolProperty(
        name="Recursive",
        description="Also scan sub-folders",
        default=False,
    )
    displacement_mode: EnumProperty(
        name="Height Mode",
        description="How to use height/displacement maps",
        items=[
            ("BUMP", "Bump", "Route height into a Bump node (fast, no geometry)"),
            ("DISPLACEMENT", "Displacement", "Connect to the material displacement output"),
            ("NONE", "Ignore", "Do not use height maps"),
        ],
        default="BUMP",
    )
    assign_to_selected: BoolProperty(
        name="Assign to Selected",
        description="Assign a created material to the selected objects "
        "(only when a single set is created)",
        default=False,
    )
    skip_existing: BoolProperty(
        name="Skip Existing",
        description="Do not recreate a material whose name already exists",
        default=True,
    )

    # Read-only runtime results.
    last_summary: StringProperty(name="Summary", default="")
    last_warnings: StringProperty(name="Warnings", default="")


def register() -> None:
    bpy.utils.register_class(PBR_Settings)
    bpy.types.Scene.pbr_material_creator = bpy.props.PointerProperty(type=PBR_Settings)


def unregister() -> None:
    del bpy.types.Scene.pbr_material_creator
    bpy.utils.unregister_class(PBR_Settings)
