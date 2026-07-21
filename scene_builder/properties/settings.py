"""Scene level settings for the Scene Builder add-on."""

from __future__ import annotations

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty
from bpy.types import PropertyGroup

from ..utils.builders import PRESETS


class SB_Settings(PropertyGroup):
    """Settings saved on ``Scene.scene_builder``."""

    preset: EnumProperty(
        name="Preset",
        items=[(key, label, desc) for key, label, desc in PRESETS],
        default="STUDIO",
    )
    light_strength: FloatProperty(
        name="Light Strength",
        description="Multiplier on all light energies",
        default=1.0,
        min=0.0,
        soft_max=5.0,
    )
    include_ground: BoolProperty(name="Ground Plane", default=True)
    ground_size: FloatProperty(name="Ground Size", default=20.0, min=1.0)
    shadow_catcher: BoolProperty(
        name="Shadow Catcher",
        description="Make the ground a shadow catcher (Cycles)",
        default=False,
    )
    include_camera: BoolProperty(name="Add Camera", default=True)
    view_transform: EnumProperty(
        name="View Transform",
        items=[
            ("AgX", "AgX", "Modern, wide-gamut friendly"),
            ("Filmic", "Filmic", "Classic filmic"),
            ("Standard", "Standard", "No tone mapping"),
        ],
        default="AgX",
    )
    replace_existing: BoolProperty(
        name="Replace Existing",
        description="Clear a previous build before creating a new one",
        default=True,
    )


def register() -> None:
    bpy.utils.register_class(SB_Settings)
    bpy.types.Scene.scene_builder = bpy.props.PointerProperty(type=SB_Settings)


def unregister() -> None:
    del bpy.types.Scene.scene_builder
    bpy.utils.unregister_class(SB_Settings)
