"""Scene Builder operators: build a preset and clear the build."""

from __future__ import annotations

import math

import bpy
from bpy.types import Operator
from mathutils import Vector

from ..utils import builders
from ..utils.logging_setup import get_logger

_LOG = get_logger()
_BOUNDS_TYPES = {"MESH", "CURVE", "SURFACE", "FONT", "META"}


def _subject_center(context) -> Vector:
    """Return the bounds center of selected objects, or the world origin."""
    objects = [o for o in context.selected_objects if o.type in _BOUNDS_TYPES]
    if not objects:
        return Vector((0.0, 0.0, 0.0))
    mins = [math.inf] * 3
    maxs = [-math.inf] * 3
    for obj in objects:
        for corner in obj.bound_box:
            world = obj.matrix_world @ Vector(corner)
            for i in range(3):
                mins[i] = min(mins[i], world[i])
                maxs[i] = max(maxs[i], world[i])
    return Vector(((mins[i] + maxs[i]) / 2.0 for i in range(3)))


class SB_OT_build(Operator):
    """Build the selected lighting/environment preset"""

    bl_idname = "scene_builder.build"
    bl_label = "Build Scene"
    bl_description = "Create lights, world and camera for the chosen preset"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        settings = context.scene.scene_builder
        if settings.replace_existing:
            builders.clear_build(context)

        target = _subject_center(context)
        try:
            count = builders.build_preset(context, settings.preset, target, settings)
        except Exception as exc:  # pragma: no cover - defensive
            _LOG.exception("Scene build failed")
            self.report({"ERROR"}, f"Build failed: {exc}")
            return {"CANCELLED"}

        self.report({"INFO"}, f"Built '{settings.preset}' ({count} object(s))")
        return {"FINISHED"}


class SB_OT_clear(Operator):
    """Remove everything the Scene Builder created"""

    bl_idname = "scene_builder.clear"
    bl_label = "Clear Build"
    bl_description = "Delete the SceneBuilder collection's objects"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        removed = builders.clear_build(context)
        self.report({"INFO"}, f"Removed {removed} object(s)")
        return {"FINISHED"}
