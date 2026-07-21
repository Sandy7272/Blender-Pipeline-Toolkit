"""Analyze operator: gathers statistics and an optimization score without
modifying any data."""

from __future__ import annotations

import bpy
from bpy.types import Operator

from ..utils.logging_setup import get_logger
from ..utils.stats import compute_score, gather_stats, human_bytes

_LOG = get_logger()


def get_scope_objects(context) -> list:
    """Return the objects in the active scope (selection or whole scene)."""
    settings = context.scene.asset_optimizer
    if settings.scope == "SELECTED":
        return list(context.selected_objects)
    return list(context.scene.objects)


class AO_OT_analyze(Operator):
    """Analyze the selected scope and compute an optimization score"""

    bl_idname = "asset_optimizer.analyze"
    bl_label = "Analyze"
    bl_description = "Inspect the scope and report statistics and a score (no changes made)"
    bl_options = {"REGISTER"}

    @classmethod
    def poll(cls, context) -> bool:
        return context.scene is not None and len(context.scene.objects) > 0

    def execute(self, context):
        settings = context.scene.asset_optimizer
        objects = get_scope_objects(context)

        if not objects:
            self.report({"WARNING"}, "No objects in scope to analyze.")
            return {"CANCELLED"}

        stats = gather_stats(objects)
        score, grade, suggestions = compute_score(stats, settings.target)

        settings.last_score = score
        settings.last_grade = grade
        settings.last_summary = (
            f"{stats.mesh_count} meshes | "
            f"{stats.triangle_count:,} tris | "
            f"{stats.ngon_count:,} n-gons | "
            f"{human_bytes(stats.estimated_bytes)}"
        )
        settings.last_suggestions = "\n".join(suggestions)

        _LOG.info(
            "Analyze: score=%d (%s) tris=%d ngons=%d",
            score,
            grade,
            stats.triangle_count,
            stats.ngon_count,
        )
        self.report(
            {"INFO"},
            f"Score {score}/100 ({grade}) - {stats.triangle_count:,} triangles",
        )
        return {"FINISHED"}
