"""Validate a texture folder without creating any materials."""

from __future__ import annotations

import os

import bpy
from bpy.types import Operator

from ..utils import naming, validation
from ..utils.logging_setup import get_logger

_LOG = get_logger()


class PBR_OT_validate(Operator):
    """Scan the texture folder and report issues without creating materials"""

    bl_idname = "pbr_material_creator.validate"
    bl_label = "Validate"
    bl_description = "Detect texture sets and report missing maps / resolution issues"
    bl_options = {"REGISTER"}

    def execute(self, context):
        settings = context.scene.pbr_material_creator
        folder = bpy.path.abspath(settings.texture_folder)

        if not os.path.isdir(folder):
            self.report({"ERROR"}, f"Folder does not exist: {folder}")
            return {"CANCELLED"}

        sets = naming.scan_folder(folder, settings.recursive)
        if not sets:
            self.report({"WARNING"}, "No recognizable texture sets found.")
            settings.last_summary = "No texture sets found."
            settings.last_warnings = ""
            return {"CANCELLED"}

        warnings = validation.validate_all(sets)
        detail = ", ".join(
            f"{name} ({len(maps)} maps)" for name, maps in sets.items()
        )
        settings.last_summary = f"{len(sets)} set(s): {detail}"
        settings.last_warnings = "\n".join(warnings)

        _LOG.info("Validated %d set(s), %d warning(s)", len(sets), len(warnings))
        self.report(
            {"INFO"},
            f"{len(sets)} set(s) detected, {len(warnings)} warning(s)",
        )
        return {"FINISHED"}
