"""Scan cleanup primitives for photogrammetry meshes.

Most operations run on a single ``bmesh`` (built once by the operator) so that
merge/island-removal/hole-fill/smooth/normals happen in one efficient pass.
Decimation is a modifier and is applied separately.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, List

import bmesh
import bpy

from .logging_setup import get_logger

if TYPE_CHECKING:  # pragma: no cover - typing only
    from bmesh.types import BMesh, BMFace
    from bpy.types import Context, Object

_LOG = get_logger()


def read_bmesh(obj: "Object") -> "BMesh":
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    return bm


def write_bmesh(obj: "Object", bm: "BMesh") -> None:
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def merge_by_distance(bm: "BMesh", threshold: float) -> int:
    """Weld coincident scan vertices. Returns vertices removed."""
    if threshold <= 0.0:
        return 0
    before = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=threshold)
    return max(before - len(bm.verts), 0)


def _face_islands(bm: "BMesh") -> List[List["BMFace"]]:
    """Return connected face components (islands)."""
    visited = set()
    islands: List[List["BMFace"]] = []
    for face in bm.faces:
        if face in visited:
            continue
        stack = [face]
        visited.add(face)
        component: List["BMFace"] = []
        while stack:
            current = stack.pop()
            component.append(current)
            for edge in current.edges:
                for linked in edge.link_faces:
                    if linked not in visited:
                        visited.add(linked)
                        stack.append(linked)
        islands.append(component)
    return islands


def remove_small_islands(bm: "BMesh", min_faces: int) -> int:
    """Delete disconnected islands smaller than ``min_faces``. Returns islands removed."""
    if min_faces <= 0:
        return 0
    removed = 0
    for island in _face_islands(bm):
        if len(island) < min_faces:
            bmesh.ops.delete(bm, geom=island, context="FACES")
            removed += 1
    return removed


def fill_holes(bm: "BMesh", max_sides: int) -> int:
    """Fill boundary holes up to ``max_sides`` edges. Returns faces created."""
    before = len(bm.faces)
    bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=max_sides)
    return max(len(bm.faces) - before, 0)


def smooth(bm: "BMesh", iterations: int, factor: float) -> None:
    """Laplacian-style vertex smoothing."""
    for _ in range(max(iterations, 0)):
        bmesh.ops.smooth_vert(
            bm,
            verts=bm.verts[:],
            factor=factor,
            use_axis_x=True,
            use_axis_y=True,
            use_axis_z=True,
        )


def recalculate_normals(bm: "BMesh") -> None:
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])


def decimate_object(context: "Context", obj: "Object", ratio: float) -> int:
    """Collapse-decimate a mesh via a modifier. Returns faces removed."""
    if obj.type != "MESH" or obj.data.users > 1 or ratio >= 1.0:
        return 0
    before = len(obj.data.polygons)
    modifier = obj.modifiers.new("PC_Decimate", "DECIMATE")
    modifier.decimate_type = "COLLAPSE"
    modifier.ratio = ratio
    override = {"active_object": obj, "object": obj}
    try:
        with context.temp_override(**override):
            bpy.ops.object.modifier_apply(modifier=modifier.name)
    except RuntimeError as exc:
        _LOG.warning("Decimate failed on %s: %s", obj.name, exc)
        obj.modifiers.remove(modifier)
        return 0
    return max(before - len(obj.data.polygons), 0)
