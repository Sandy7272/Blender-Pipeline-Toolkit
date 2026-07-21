"""Scene level settings for the Photogrammetry Cleanup add-on."""

from __future__ import annotations

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty, StringProperty
from bpy.types import PropertyGroup


class PC_Settings(PropertyGroup):
    """Settings saved on ``Scene.photogrammetry_cleanup``."""

    scope: EnumProperty(
        name="Scope",
        items=[
            ("SELECTED", "Selected", "Only selected objects"),
            ("SCENE", "Whole Scene", "Every object in the scene"),
        ],
        default="SELECTED",
    )

    merge: BoolProperty(name="Merge by Distance", default=True)
    merge_distance: FloatProperty(
        name="Merge Distance", default=0.0005, min=0.0, max=1.0,
        precision=5, subtype="DISTANCE",
    )

    remove_islands: BoolProperty(name="Remove Small Islands", default=True)
    min_island_faces: IntProperty(
        name="Min Island Faces",
        description="Islands with fewer faces than this are deleted",
        default=25, min=1,
    )

    fill_holes: BoolProperty(name="Fill Holes", default=True)
    hole_max_sides: IntProperty(name="Max Hole Sides", default=100, min=3)

    smooth: BoolProperty(name="Smooth", default=False)
    smooth_iterations: IntProperty(name="Iterations", default=2, min=1, max=50)
    smooth_factor: FloatProperty(name="Factor", default=0.5, min=0.0, max=1.0)

    recalc_normals: BoolProperty(name="Recalculate Normals", default=True)

    decimate: BoolProperty(name="Decimate", default=True)
    decimate_ratio: FloatProperty(
        name="Decimate Ratio", default=0.5, min=0.0, max=1.0,
    )

    last_summary: StringProperty(default="")


def register() -> None:
    bpy.utils.register_class(PC_Settings)
    bpy.types.Scene.photogrammetry_cleanup = bpy.props.PointerProperty(type=PC_Settings)


def unregister() -> None:
    del bpy.types.Scene.photogrammetry_cleanup
    bpy.utils.unregister_class(PC_Settings)
