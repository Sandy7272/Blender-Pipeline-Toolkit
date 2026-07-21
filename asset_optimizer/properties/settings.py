"""Scene level settings for the Asset Optimizer, exposed as a PropertyGroup.

Registered on ``Scene.asset_optimizer`` so that every setting is saved with the
.blend file and is accessible from operators and panels.
"""

from __future__ import annotations

import bpy
from bpy.props import (
    BoolProperty,
    EnumProperty,
    FloatProperty,
    IntProperty,
    StringProperty,
)
from bpy.types import PropertyGroup

from ..utils.stats import TARGET_PRESETS

_TARGET_ITEMS = [
    (key, str(preset["label"]), f"Optimize for {preset['label']}")
    for key, preset in TARGET_PRESETS.items()
]


class AO_Settings(PropertyGroup):
    """All user configurable optimization settings."""

    # --- Scope & target -----------------------------------------------------
    scope: EnumProperty(
        name="Scope",
        description="Which objects to optimize",
        items=[
            ("SELECTED", "Selected", "Only the selected objects", "RESTRICT_SELECT_OFF", 0),
            ("SCENE", "Whole Scene", "Every object in the current scene", "SCENE_DATA", 1),
        ],
        default="SELECTED",
    )
    target: EnumProperty(
        name="Target",
        description="Engine/platform the assets are being prepared for",
        items=_TARGET_ITEMS,
        default="GENERIC",
    )

    # --- Mesh cleanup -------------------------------------------------------
    merge_by_distance: BoolProperty(
        name="Merge by Distance",
        description="Weld vertices closer than the threshold",
        default=True,
    )
    merge_threshold: FloatProperty(
        name="Merge Distance",
        description="Vertices closer than this are merged",
        default=0.0001,
        min=0.0,
        max=1.0,
        precision=5,
        step=0.001,
        subtype="DISTANCE",
    )
    delete_loose: BoolProperty(
        name="Delete Loose Geometry",
        description="Remove stray vertices and wire edges not connected to faces",
        default=True,
    )
    recalc_normals: BoolProperty(
        name="Recalculate Normals",
        description="Make face normals point consistently outward",
        default=True,
    )
    dissolve_degenerate: BoolProperty(
        name="Dissolve Degenerate",
        description="Collapse zero-area faces and zero-length edges",
        default=False,
    )
    degenerate_threshold: FloatProperty(
        name="Degenerate Distance",
        description="Threshold below which geometry is considered degenerate",
        default=0.0001,
        min=0.0,
        max=1.0,
        precision=5,
        subtype="DISTANCE",
    )
    triangulate: BoolProperty(
        name="Triangulate",
        description="Convert all faces to triangles (recommended for export)",
        default=False,
    )

    # --- Object / data cleanup ---------------------------------------------
    delete_hidden: BoolProperty(
        name="Delete Hidden Meshes",
        description="Remove mesh objects hidden in the viewport or render",
        default=False,
    )
    delete_empties: BoolProperty(
        name="Delete Childless Empties",
        description="Remove empty objects that have no children",
        default=False,
    )
    delete_cameras: BoolProperty(
        name="Delete Cameras",
        description="Remove camera objects",
        default=False,
    )
    delete_lights: BoolProperty(
        name="Delete Lights",
        description="Remove light objects",
        default=False,
    )
    merge_duplicate_materials: BoolProperty(
        name="Merge Duplicate Materials",
        description="Remap 'Name.001' duplicates onto their base material",
        default=True,
    )

    # --- Transforms & modifiers --------------------------------------------
    apply_location: BoolProperty(name="Apply Location", default=False)
    apply_rotation: BoolProperty(name="Apply Rotation", default=False)
    apply_scale: BoolProperty(name="Apply Scale", default=True)
    apply_modifiers: BoolProperty(
        name="Apply Modifiers",
        description="Apply all enabled modifiers before other cleanup",
        default=False,
    )

    # --- Reporting ----------------------------------------------------------
    write_report: BoolProperty(
        name="Write Report",
        description="Export a before/after report after optimizing",
        default=False,
    )
    report_directory: StringProperty(
        name="Report Folder",
        description="Where to save optimization reports",
        default="//",
        subtype="DIR_PATH",
    )
    report_format: EnumProperty(
        name="Report Format",
        items=[
            ("CSV", "CSV", "Comma separated values"),
            ("HTML", "HTML", "Styled HTML report"),
            ("BOTH", "CSV + HTML", "Both formats"),
        ],
        default="HTML",
    )

    # --- Read-only runtime results (populated by operators) -----------------
    last_score: IntProperty(name="Last Score", default=-1)
    last_grade: StringProperty(name="Last Grade", default="")
    last_summary: StringProperty(name="Last Summary", default="")
    last_suggestions: StringProperty(name="Last Suggestions", default="")


def register() -> None:
    bpy.utils.register_class(AO_Settings)
    bpy.types.Scene.asset_optimizer = bpy.props.PointerProperty(type=AO_Settings)


def unregister() -> None:
    del bpy.types.Scene.asset_optimizer
    bpy.utils.unregister_class(AO_Settings)
