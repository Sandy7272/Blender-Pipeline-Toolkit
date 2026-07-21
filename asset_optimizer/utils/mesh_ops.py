"""Low level mesh cleanup operations built on ``bmesh``.

Every function here works directly on mesh *data* through ``bmesh`` rather than
relying on operators that require a specific mode or an active object. This keeps
the operations fast, undo-friendly and, importantly, functional in Blender's
``--background`` mode where there is no 3D viewport context.

The typical usage pattern is::

    bm = read_bmesh(obj)
    stats = {}
    stats["merged"] = merge_by_distance(bm, 0.0001)
    stats["loose"] = delete_loose(bm)
    recalculate_normals(bm)
    write_bmesh(obj, bm)
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import bmesh

if TYPE_CHECKING:  # pragma: no cover - typing only
    from bmesh.types import BMesh
    from bpy.types import Object


def read_bmesh(obj: "Object") -> "BMesh":
    """Create a :class:`BMesh` from a mesh object's evaluated-free data."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    return bm


def write_bmesh(obj: "Object", bm: "BMesh") -> None:
    """Write a :class:`BMesh` back to the object's mesh and free it."""
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def merge_by_distance(bm: "BMesh", threshold: float) -> int:
    """Merge vertices closer than ``threshold``.

    Returns the number of vertices removed.
    """
    if threshold <= 0.0:
        return 0
    before = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=threshold)
    return max(before - len(bm.verts), 0)


def delete_loose(
    bm: "BMesh",
    use_verts: bool = True,
    use_edges: bool = True,
    use_faces: bool = False,
) -> int:
    """Delete loose geometry (unconnected verts/edges/faces).

    Returns the total number of elements removed.
    """
    removed = 0

    if use_faces:
        stray_faces = [f for f in bm.faces if all(len(e.link_faces) == 1 for e in f.edges) and len(f.verts) == 0]
        if stray_faces:
            bmesh.ops.delete(bm, geom=stray_faces, context="FACES")
            removed += len(stray_faces)

    if use_edges:
        wire_edges = [e for e in bm.edges if not e.link_faces]
        if wire_edges:
            removed += len(wire_edges)
            bmesh.ops.delete(bm, geom=wire_edges, context="EDGES")

    if use_verts:
        loose_verts = [v for v in bm.verts if not v.link_edges]
        if loose_verts:
            removed += len(loose_verts)
            bmesh.ops.delete(bm, geom=loose_verts, context="VERTS")

    return removed


def recalculate_normals(bm: "BMesh") -> None:
    """Recalculate face normals so they point outward consistently."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])


def triangulate(bm: "BMesh") -> int:
    """Triangulate all faces. Returns the number of faces before triangulation
    that had more than three vertices."""
    ngons = [f for f in bm.faces if len(f.verts) > 3]
    if ngons:
        bmesh.ops.triangulate(bm, faces=ngons)
    return len(ngons)


def dissolve_degenerate(bm: "BMesh", threshold: float) -> None:
    """Collapse zero-area faces and zero-length edges below ``threshold``."""
    if threshold <= 0.0:
        return
    bmesh.ops.dissolve_degenerate(bm, dist=threshold, edges=bm.edges[:])


def count_ngons(bm: "BMesh") -> int:
    """Return the number of faces with more than four vertices."""
    return sum(1 for f in bm.faces if len(f.verts) > 4)


def count_triangles(bm: "BMesh") -> int:
    """Return the triangle count of the mesh as it would be rendered."""
    total = 0
    for f in bm.faces:
        verts = len(f.verts)
        if verts >= 3:
            total += verts - 2
    return total


def count_non_manifold_edges(bm: "BMesh") -> int:
    """Return the number of non-manifold edges (0 or >2 linked faces)."""
    return sum(1 for e in bm.edges if not e.is_manifold and e.is_wire is False)
