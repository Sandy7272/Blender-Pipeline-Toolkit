"""Generate UCX convex collision meshes for Unreal.

Unreal automatically imports meshes named ``UCX_<MeshName>_NN`` as the collision
for ``<MeshName>``. Here we build a convex hull of the source mesh.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Optional

import bmesh
import bpy

from .logging_setup import get_logger

if TYPE_CHECKING:  # pragma: no cover - typing only
    from bpy.types import Collection, Object

_LOG = get_logger()


def _target_collection(obj: "Object") -> "Collection":
    if obj.users_collection:
        return obj.users_collection[0]
    return bpy.context.scene.collection


def make_ucx(obj: "Object", index: int = 0) -> Optional["Object"]:
    """Create a convex-hull UCX collision object for ``obj``.

    Returns the new object, or ``None`` if the source has no geometry.
    """
    if obj.type != "MESH" or not obj.data.vertices:
        return None

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    try:
        result = bmesh.ops.convex_hull(bm, input=bm.verts)
        interior = [
            g for g in (result["geom_unused"] + result["geom_interior"])
            if isinstance(g, bmesh.types.BMVert)
        ]
        if interior:
            bmesh.ops.delete(bm, geom=interior, context="VERTS")

        ucx_mesh = bpy.data.meshes.new(f"UCX_{obj.name}_{index:02d}")
        bm.to_mesh(ucx_mesh)
    finally:
        bm.free()

    ucx_obj = bpy.data.objects.new(f"UCX_{obj.name}_{index:02d}", ucx_mesh)
    _target_collection(obj).objects.link(ucx_obj)
    ucx_obj.matrix_world = obj.matrix_world.copy()
    _LOG.info("Created collision %s", ucx_obj.name)
    return ucx_obj
