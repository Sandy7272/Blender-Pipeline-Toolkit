"""Photogrammetry cleanup operator."""

from __future__ import annotations

from collections import OrderedDict

import bpy
from bpy.types import Operator

from ..utils import cleanup
from ..utils.logging_setup import get_logger

_LOG = get_logger()


def _scope_meshes(context):
    settings = context.scene.photogrammetry_cleanup
    objects = (
        context.selected_objects
        if settings.scope == "SELECTED"
        else context.scene.objects
    )
    return [o for o in objects if o.type == "MESH"]


class PC_OT_clean(Operator):
    """Clean a photogrammetry/scan mesh (merge, de-noise, fill, smooth, decimate)"""

    bl_idname = "photogrammetry_cleanup.clean"
    bl_label = "Clean Scan"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context) -> bool:
        return context.scene is not None and len(context.scene.objects) > 0

    def execute(self, context):
        settings = context.scene.photogrammetry_cleanup
        meshes = _scope_meshes(context)
        if not meshes:
            self.report({"WARNING"}, "No mesh objects in scope.")
            return {"CANCELLED"}

        counters: "OrderedDict[str, int]" = OrderedDict()

        def bump(key, amount=1):
            if amount:
                counters[key] = counters.get(key, 0) + amount

        tris_before = sum(
            sum(max(p.loop_total - 2, 0) for p in o.data.polygons) for o in meshes
        )

        for obj in meshes:
            needs_bmesh = any((
                settings.merge, settings.remove_islands, settings.fill_holes,
                settings.smooth, settings.recalc_normals,
            ))
            if needs_bmesh and obj.data.polygons:
                bm = cleanup.read_bmesh(obj)
                try:
                    if settings.merge:
                        bump("Vertices merged", cleanup.merge_by_distance(bm, settings.merge_distance))
                    if settings.remove_islands:
                        bump("Islands removed", cleanup.remove_small_islands(bm, settings.min_island_faces))
                    if settings.fill_holes:
                        bump("Holes filled", cleanup.fill_holes(bm, settings.hole_max_sides))
                    if settings.smooth:
                        cleanup.smooth(bm, settings.smooth_iterations, settings.smooth_factor)
                    if settings.recalc_normals:
                        cleanup.recalculate_normals(bm)
                    cleanup.write_bmesh(obj, bm)
                except Exception:  # pragma: no cover - defensive
                    bm.free()
                    raise

            if settings.decimate:
                bump("Faces decimated",
                     cleanup.decimate_object(context, obj, settings.decimate_ratio))

        tris_after = sum(
            sum(max(p.loop_total - 2, 0) for p in o.data.polygons)
            for o in meshes if o.name in bpy.data.objects
        )
        settings.last_summary = (
            f"{tris_before:,} -> {tris_after:,} tris | "
            + (", ".join(f"{k}: {v}" for k, v in counters.items()) or "no changes")
        )
        _LOG.info("Scan cleanup: %s", settings.last_summary)
        self.report({"INFO"}, f"Cleaned {len(meshes)} mesh(es): {tris_before:,} -> {tris_after:,} tris")
        return {"FINISHED"}
