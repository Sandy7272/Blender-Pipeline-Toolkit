"""Scene level settings for the Asset Validator."""

from __future__ import annotations

import bpy
from bpy.props import BoolProperty, EnumProperty, IntProperty, StringProperty
from bpy.types import PropertyGroup


class AV_Settings(PropertyGroup):
    """Settings saved on ``Scene.asset_validator``."""

    scope: EnumProperty(
        name="Scope",
        items=[
            ("SELECTED", "Selected", "Only selected objects"),
            ("SCENE", "Whole Scene", "Every object in the scene"),
        ],
        default="SCENE",
    )

    # --- Checks -------------------------------------------------------------
    chk_scale: BoolProperty(name="Scale (negative / unapplied)", default=True)
    chk_uvs: BoolProperty(name="UV Maps (missing / multiple)", default=True)
    chk_materials: BoolProperty(name="Missing Material", default=True)
    chk_ngons: BoolProperty(name="N-gons", default=True)
    chk_poly_budget: BoolProperty(name="Polygon Budget", default=False)
    chk_naming: BoolProperty(name="Naming Convention", default=True)
    chk_non_manifold: BoolProperty(name="Non-Manifold Edges", default=True)
    chk_loose: BoolProperty(name="Loose Geometry", default=True)
    chk_zero_area: BoolProperty(name="Zero-Area Faces", default=True)
    chk_inverted_normals: BoolProperty(name="Inverted Normals", default=True)

    poly_budget: IntProperty(
        name="Triangle Budget", default=100000, min=1, soft_max=2000000
    )

    # --- Auto-fix -----------------------------------------------------------
    fix_scale: BoolProperty(name="Apply Scale", default=True)
    fix_normals: BoolProperty(name="Recalculate Normals", default=True)
    fix_loose: BoolProperty(name="Remove Loose Geometry", default=True)

    # --- Reporting ----------------------------------------------------------
    write_report: BoolProperty(name="Write Report", default=False)
    report_directory: StringProperty(
        name="Report Folder", default="//", subtype="DIR_PATH"
    )
    report_format: EnumProperty(
        name="Format",
        items=[
            ("HTML", "HTML", "Styled HTML report"),
            ("CSV", "CSV", "CSV"),
            ("BOTH", "CSV + HTML", "Both"),
        ],
        default="HTML",
    )

    # --- Runtime results ----------------------------------------------------
    last_errors: IntProperty(default=0)
    last_warnings: IntProperty(default=0)
    last_infos: IntProperty(default=0)
    last_report: StringProperty(default="")
    has_result: BoolProperty(default=False)


def register() -> None:
    bpy.utils.register_class(AV_Settings)
    bpy.types.Scene.asset_validator = bpy.props.PointerProperty(type=AV_Settings)


def unregister() -> None:
    del bpy.types.Scene.asset_validator
    bpy.utils.unregister_class(AV_Settings)
