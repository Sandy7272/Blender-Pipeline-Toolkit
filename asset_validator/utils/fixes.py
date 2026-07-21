"""Safe auto-fixes for a subset of validation issues.

Deliberately conservative: only applies scale, recalculates normals and removes
loose geometry. Anything ambiguous (renaming, retopology) is left to the user.
"""

from __future__ import annotations

from collections import OrderedDict
from typing import TYPE_CHECKING, Iterable

import bmesh
import bpy

from .logging_setup import get_logger

if TYPE_CHECKING:  # pragma: no cover - typing only
    from bpy.types import Context, Object

_LOG = get_logger()


def _apply_scale(context: "Context", obj: "Object") -> bool:
    if obj.data.users > 1:
        return False
    override = {
        "active_object": obj,
        "object": obj,
        "selected_objects": [obj],
        "selected_editable_objects": [obj],
    }
    try:
        with context.temp_override(**override):
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    except RuntimeError as exc:
        _LOG.warning("Could not apply scale on %s: %s", obj.name, exc)
        return False
    return True


def autofix(context: "Context", objects: Iterable["Object"], settings) -> "OrderedDict[str, int]":
    """Apply the enabled safe fixes. Returns a counter of what changed."""
    counts: "OrderedDict[str, int]" = OrderedDict()

    def bump(key: str, amount: int = 1) -> None:
        if amount:
            counts[key] = counts.get(key, 0) + amount

    for obj in objects:
        if obj.type != "MESH":
            continue

        if settings.fix_scale and any(abs(s - 1.0) > 1e-4 for s in obj.scale):
            if _apply_scale(context, obj):
                bump("Scale applied")

        if not (settings.fix_normals or settings.fix_loose):
            continue
        if not obj.data.polygons and not settings.fix_loose:
            continue

        bm = bmesh.new()
        bm.from_mesh(obj.data)
        try:
            if settings.fix_loose:
                wire = [e for e in bm.edges if not e.link_faces]
                if wire:
                    bmesh.ops.delete(bm, geom=wire, context="EDGES")
                    bump("Wire edges removed", len(wire))
                loose = [v for v in bm.verts if not v.link_edges]
                if loose:
                    bmesh.ops.delete(bm, geom=loose, context="VERTS")
                    bump("Loose verts removed", len(loose))
            if settings.fix_normals:
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
                bump("Normals recalculated")
            bm.to_mesh(obj.data)
            obj.data.update()
        finally:
            bm.free()

    return counts
