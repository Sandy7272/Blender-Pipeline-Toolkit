"""Headless smoke/integration tests for the Asset Optimizer add-on.

Run with::

    blender --background --python asset_optimizer/tests/test_headless.py

The script builds a small synthetic scene with known defects (coincident
vertices, a loose vertex, a duplicate material, unapplied scale), registers the
add-on, runs Analyze and Optimize, and asserts the outcomes. It exits with a
non-zero status if any assertion fails so it can be used in CI.
"""

from __future__ import annotations

import os
import sys

import bmesh
import bpy

# Make the add-on package importable (…/asset_optimizer/tests/this_file).
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_ADDON_PARENT = os.path.dirname(os.path.dirname(_THIS_DIR))
if _ADDON_PARENT not in sys.path:
    sys.path.insert(0, _ADDON_PARENT)

import asset_optimizer  # noqa: E402


_FAILURES: list[str] = []


def check(condition: bool, message: str) -> None:
    status = "PASS" if condition else "FAIL"
    print(f"  [{status}] {message}")
    if not condition:
        _FAILURES.append(message)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def build_defective_object() -> bpy.types.Object:
    """Create a mesh with duplicated (coincident) geometry and a loose vertex."""
    mesh = bpy.data.meshes.new("TestMesh")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0)
    # Duplicate all geometry in place -> coincident doubles to be merged.
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.duplicate(bm, geom=geom)
    # A single isolated vertex far away -> loose geometry to be deleted.
    bm.verts.new((10.0, 10.0, 10.0))
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("TestObject", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.scale = (2.0, 2.0, 2.0)  # unapplied scale

    # Two materials that are duplicates by naming convention.
    base = bpy.data.materials.new("SharedMat")
    dup = bpy.data.materials.new("SharedMat.001")
    obj.data.materials.append(dup)
    return obj


def test_analyze() -> None:
    print("test_analyze:")
    reset_scene()
    build_defective_object()
    settings = bpy.context.scene.asset_optimizer
    settings.scope = "SCENE"
    settings.target = "THREEJS"

    result = bpy.ops.asset_optimizer.analyze()
    check(result == {"FINISHED"}, "analyze operator returns FINISHED")
    check(settings.last_score >= 0, "analyze populated a score")
    check(settings.last_grade != "", "analyze populated a grade")


def test_optimize() -> None:
    print("test_optimize:")
    reset_scene()
    obj = build_defective_object()
    verts_before = len(obj.data.vertices)

    settings = bpy.context.scene.asset_optimizer
    settings.scope = "SCENE"
    settings.merge_by_distance = True
    settings.merge_threshold = 0.0001
    settings.delete_loose = True
    settings.recalc_normals = True
    settings.triangulate = True
    settings.apply_scale = True
    settings.apply_location = False
    settings.apply_rotation = False
    settings.merge_duplicate_materials = True
    settings.write_report = False

    result = bpy.ops.asset_optimizer.optimize()
    check(result == {"FINISHED"}, "optimize operator returns FINISHED")

    verts_after = len(obj.data.vertices)
    check(verts_after < verts_before, f"vertices reduced ({verts_before} -> {verts_after})")

    # Loose vertex removed and doubles merged: a single 1x1 quad -> 4 verts,
    # triangulated into 2 tris.
    check(verts_after == 4, f"merged + loose-cleaned down to 4 verts (got {verts_after})")
    check(len(obj.data.polygons) == 2, "quad triangulated into 2 faces")

    scale_applied = all(abs(s - 1.0) < 1e-5 for s in obj.scale)
    check(scale_applied, f"scale applied to 1.0 (got {tuple(obj.scale)})")

    check("SharedMat.001" not in bpy.data.materials, "duplicate material merged away")
    check("SharedMat" in bpy.data.materials, "base material retained")


def test_report_files(tmp_dir: str) -> None:
    print("test_report_files:")
    reset_scene()
    build_defective_object()
    settings = bpy.context.scene.asset_optimizer
    settings.scope = "SCENE"
    settings.write_report = True
    settings.report_format = "BOTH"
    settings.report_directory = tmp_dir

    bpy.ops.asset_optimizer.optimize()
    files = os.listdir(tmp_dir)
    check(any(f.endswith(".csv") for f in files), "CSV report written")
    check(any(f.endswith(".html") for f in files), "HTML report written")


def main() -> None:
    print("=" * 60)
    print("Asset Optimizer - headless test suite")
    print("=" * 60)

    asset_optimizer.register()
    try:
        test_analyze()
        test_optimize()

        import tempfile

        with tempfile.TemporaryDirectory() as tmp_dir:
            test_report_files(tmp_dir)
    finally:
        asset_optimizer.unregister()

    print("=" * 60)
    if _FAILURES:
        print(f"RESULT: {len(_FAILURES)} FAILURE(S)")
        for message in _FAILURES:
            print(f"  - {message}")
        sys.exit(1)
    print("RESULT: ALL TESTS PASSED")


if __name__ == "__main__":
    main()
