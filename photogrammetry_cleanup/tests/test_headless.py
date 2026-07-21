"""Headless tests for the Photogrammetry Cleanup add-on.

Run with::

    blender --background --python photogrammetry_cleanup/tests/test_headless.py
"""

from __future__ import annotations

import os
import sys

import bmesh
import bpy

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_ADDON_PARENT = os.path.dirname(os.path.dirname(_THIS_DIR))
if _ADDON_PARENT not in sys.path:
    sys.path.insert(0, _ADDON_PARENT)

import photogrammetry_cleanup  # noqa: E402
from photogrammetry_cleanup.utils import cleanup  # noqa: E402

_FAILURES: list[str] = []


def check(condition: bool, message: str) -> None:
    print(f"  [{'PASS' if condition else 'FAIL'}] {message}")
    if not condition:
        _FAILURES.append(message)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def grid_bmesh(segments: int = 6, size: float = 2.0):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=segments, y_segments=segments, size=size)
    return bm


def add_far_island(bm) -> None:
    verts = [
        bm.verts.new((100.0 + dx, 100.0 + dy, 100.0))
        for dx, dy in ((0, 0), (1, 0), (1, 1), (0, 1))
    ]
    bm.faces.new(verts)


def test_merge() -> None:
    print("test_merge:")
    bm = grid_bmesh()
    before = len(bm.verts)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.duplicate(bm, geom=geom)  # coincident doubles
    merged = cleanup.merge_by_distance(bm, 0.0001)
    check(merged > 0, f"merged coincident verts ({merged})")
    check(len(bm.verts) == before, "vertex count back to original after merge")
    bm.free()


def test_remove_islands() -> None:
    print("test_remove_islands:")
    bm = grid_bmesh()
    add_far_island(bm)
    removed = cleanup.remove_small_islands(bm, min_faces=5)
    check(removed == 1, f"one small island removed (got {removed})")
    check(not any(v.co.x > 50 for v in bm.verts), "far island geometry deleted")
    bm.free()


def test_fill_holes() -> None:
    print("test_fill_holes:")
    bm = grid_bmesh(segments=4)
    interior = next(
        (f for f in bm.faces if all(len(e.link_faces) == 2 for e in f.edges)),
        None,
    )
    check(interior is not None, "found an interior face to remove")
    bmesh.ops.delete(bm, geom=[interior], context="FACES_ONLY")
    filled = cleanup.fill_holes(bm, max_sides=100)
    check(filled >= 1, f"hole filled ({filled} face(s))")
    bm.free()


def test_decimate() -> None:
    print("test_decimate:")
    reset_scene()
    bm = grid_bmesh(segments=10)
    mesh = bpy.data.meshes.new("ScanMesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Scan", mesh)
    bpy.context.scene.collection.objects.link(obj)

    before = len(obj.data.polygons)
    removed = cleanup.decimate_object(bpy.context, obj, 0.25)
    check(removed > 0, f"decimate removed faces ({removed})")
    check(len(obj.data.polygons) < before, "polygon count reduced")


def test_operator() -> None:
    print("test_operator:")
    reset_scene()
    bm = grid_bmesh(segments=8)
    add_far_island(bm)
    mesh = bpy.data.meshes.new("ScanMesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Scan", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    settings = bpy.context.scene.photogrammetry_cleanup
    settings.scope = "SELECTED"
    settings.merge = True
    settings.remove_islands = True
    settings.min_island_faces = 5
    settings.fill_holes = False
    settings.smooth = False
    settings.recalc_normals = True
    settings.decimate = True
    settings.decimate_ratio = 0.5

    tris_before = sum(max(p.loop_total - 2, 0) for p in obj.data.polygons)
    result = bpy.ops.photogrammetry_cleanup.clean()
    check(result == {"FINISHED"}, "clean returns FINISHED")

    tris_after = sum(max(p.loop_total - 2, 0) for p in obj.data.polygons)
    check(tris_after < tris_before, f"tris reduced ({tris_before} -> {tris_after})")
    check(not any(v.co.x > 50 for v in obj.data.vertices), "floating island removed by operator")


def main() -> None:
    print("=" * 60)
    print("Photogrammetry Cleanup - headless test suite")
    print("=" * 60)
    photogrammetry_cleanup.register()
    try:
        test_merge()
        test_remove_islands()
        test_fill_holes()
        test_decimate()
        test_operator()
    finally:
        photogrammetry_cleanup.unregister()

    print("=" * 60)
    if _FAILURES:
        print(f"RESULT: {len(_FAILURES)} FAILURE(S)")
        for message in _FAILURES:
            print(f"  - {message}")
        sys.exit(1)
    print("RESULT: ALL TESTS PASSED")


if __name__ == "__main__":
    main()
