"""Scene level settings for the Render Automation add-on."""

from __future__ import annotations

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty, StringProperty
from bpy.types import PropertyGroup


class RA_Settings(PropertyGroup):
    """Settings saved on ``Scene.render_automation``."""

    scope: EnumProperty(
        name="Subject",
        items=[
            ("SELECTED", "Selected", "Frame the selected objects"),
            ("SCENE", "Whole Scene", "Frame the whole scene"),
        ],
        default="SELECTED",
    )
    mode: EnumProperty(
        name="Mode",
        items=[
            ("ANGLES", "Standard Views", "Render the enabled orthographic-style views"),
            ("TURNTABLE", "Turntable", "Render a rotation sequence"),
            ("CAMERA", "Active Camera", "Render once from the scene's active camera"),
        ],
        default="ANGLES",
    )

    # Which named views to render in ANGLES mode.
    view_front: BoolProperty(name="Front", default=True)
    view_back: BoolProperty(name="Back", default=False)
    view_right: BoolProperty(name="Right", default=True)
    view_left: BoolProperty(name="Left", default=False)
    view_top: BoolProperty(name="Top", default=True)
    view_bottom: BoolProperty(name="Bottom", default=False)
    view_perspective: BoolProperty(name="Perspective", default=True)

    turntable_frames: IntProperty(name="Frames", default=12, min=1, max=360)

    engine: EnumProperty(
        name="Engine",
        items=[
            ("EEVEE", "EEVEE", "Fast rasterizer"),
            ("CYCLES", "Cycles", "Path tracer (higher quality, slower)"),
            ("WORKBENCH", "Workbench", "Solid preview (fastest, no lighting setup)"),
        ],
        default="EEVEE",
    )
    samples: IntProperty(name="Samples", default=64, min=1, max=4096)
    resolution: EnumProperty(
        name="Resolution",
        items=[
            ("512", "512", ""),
            ("1024", "1024", ""),
            ("2048", "2048 (2K)", ""),
            ("4096", "4096 (4K)", ""),
        ],
        default="1024",
    )
    file_format: EnumProperty(
        name="Format",
        items=[
            ("PNG", "PNG", ""),
            ("JPEG", "JPEG", ""),
            ("OPEN_EXR", "OpenEXR", ""),
        ],
        default="PNG",
    )
    transparent: BoolProperty(
        name="Transparent Background",
        description="Render with a transparent film (alpha)",
        default=True,
    )

    output_folder: StringProperty(
        name="Output Folder", default="//renders/", subtype="DIR_PATH"
    )
    base_name: StringProperty(
        name="Base Name",
        description="File name prefix (blank = scene name)",
        default="",
    )


def register() -> None:
    bpy.utils.register_class(RA_Settings)
    bpy.types.Scene.render_automation = bpy.props.PointerProperty(type=RA_Settings)


def unregister() -> None:
    del bpy.types.Scene.render_automation
    bpy.utils.unregister_class(RA_Settings)
