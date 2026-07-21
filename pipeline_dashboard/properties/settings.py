"""Scene level settings for the Pipeline Dashboard add-on."""

from __future__ import annotations

import bpy
from bpy.props import BoolProperty, IntProperty
from bpy.types import PropertyGroup


class PD_Settings(PropertyGroup):
    """Settings saved on ``Scene.pipeline_dashboard``."""

    stats_valid: BoolProperty(default=False)
    stat_objects: IntProperty(default=0)
    stat_meshes: IntProperty(default=0)
    stat_triangles: IntProperty(default=0)
    stat_materials: IntProperty(default=0)


def register() -> None:
    bpy.utils.register_class(PD_Settings)
    bpy.types.Scene.pipeline_dashboard = bpy.props.PointerProperty(type=PD_Settings)


def unregister() -> None:
    del bpy.types.Scene.pipeline_dashboard
    bpy.utils.unregister_class(PD_Settings)
