"""Create PBR materials from a folder of textures."""

from __future__ import annotations

import os

import bpy
from bpy.types import Operator

from ..utils import naming, node_builder, validation
from ..utils.logging_setup import get_logger

_LOG = get_logger()


def _assign_to_selected(context, material) -> int:
    """Assign ``material`` to selected mesh objects. Returns count assigned."""
    count = 0
    for obj in context.selected_objects:
        if obj.type != "MESH":
            continue
        if obj.data.materials:
            obj.data.materials[0] = material
        else:
            obj.data.materials.append(material)
        count += 1
    return count


class PBR_OT_create(Operator):
    """Scan the texture folder and build a Principled BSDF material per set"""

    bl_idname = "pbr_material_creator.create"
    bl_label = "Create Materials"
    bl_description = "Detect texture sets in the folder and build PBR materials"
    bl_options = {"REGISTER", "UNDO"}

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

        created = []
        skipped = 0
        for name, maps in sets.items():
            if settings.skip_existing and name in bpy.data.materials:
                skipped += 1
                _LOG.info("Skipping existing material: %s", name)
                continue
            try:
                mat = node_builder.build_material(
                    name, maps, settings.displacement_mode
                )
                created.append(mat)
                _LOG.info("Created material '%s' from %d map(s)", name, len(maps))
            except Exception as exc:  # pragma: no cover - defensive
                _LOG.exception("Failed to build material %s", name)
                self.report({"WARNING"}, f"Failed to build '{name}': {exc}")

        assigned = 0
        if settings.assign_to_selected and len(created) == 1:
            assigned = _assign_to_selected(context, created[0])

        warnings = validation.validate_all(sets)
        settings.last_summary = (
            f"{len(created)} created, {skipped} skipped "
            f"({len(sets)} set(s) detected)"
            + (f", assigned to {assigned}" if assigned else "")
        )
        settings.last_warnings = "\n".join(warnings)

        self.report(
            {"INFO"},
            f"Created {len(created)} material(s), {skipped} skipped, "
            f"{len(warnings)} warning(s)",
        )
        return {"FINISHED"}
