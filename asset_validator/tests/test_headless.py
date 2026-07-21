"""Headless tests for the Asset Validator add-on.

Run with::

    blender --background --python asset_validator/tests/test_headless.py
"""

from __future__ import annotations

import math
import os
import sys
import tempfile

import bmesh
import bpy

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_ADDON_PARENT = os.path.dirname(os.path.dirname(_THIS_DIR))
if _ADDON_PARENT not in sys.path:
    sys.path.insert(0, _ADDON_PARENT)

import asset_validator  # noqa: E402
from asset_validator.utils import checks  # noqa: E402

_FAILURES: list[str] = []


def check(condition: bool, message: str) -> None:
    print(f"  [{'PASS' if condition else 'FAIL'}] {message}")
    if not condition:
        _FAILURES.append(message)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def build_flipped_cube() -> None:
    """A closed cube with inverted normals, default name, unapplied scale, no UV."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.reverse_faces(bm, faces=bm.faces)  # invert normals
    mesh = bpy.data.meshes.new("CubeMesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Cube", mesh)  # default name
    bpy.context.scene.collection.objects.link(obj)
    obj.scale = (2.0, 2.0, 2.0)  # unapplied scale


def build_loose_ngon() -> None:
    """A pentagon (n-gon) plus a loose vertex."""
    bm = bmesh.new()
    verts = [
        bm.verts.new((math.cos(a), math.sin(a), 0.0))
        for a in [i * 2 * math.pi / 5 for i in range(5)]
    ]
    bm.faces.new(verts)
    bm.verts.new((5.0, 5.0, 5.0))  # loose vertex
    mesh = bpy.data.meshes.new("NgonMesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("LooseGeo", mesh)
    bpy.context.scene.collection.objects.link(obj)


def enable_all_checks(settings) -> None:
    for prop in (
        "chk_scale", "chk_uvs", "chk_materials", "chk_ngons", "chk_naming",
        "chk_non_manifold", "chk_loose", "chk_zero_area", "chk_inverted_normals",
    ):
        setattr(settings, prop, True)


def categories(objects, settings) -> set:
    return {issue.category for issue in checks.validate_objects(objects, settings)}


def test_detection() -> None:
    print("test_detection:")
    reset_scene()
    build_flipped_cube()
    build_loose_ngon()
    settings = bpy.context.scene.asset_validator
    settings.scope = "SCENE"
    enable_all_checks(settings)

    result = bpy.ops.asset_validator.validate()
    check(result == {"FINISHED"}, "validate returns FINISHED")

    found = categories(list(bpy.context.scene.objects), settings)
    for expected in (
        "unapplied-scale", "inverted-normals", "missing-uv", "no-material",
        "default-name", "ngons", "loose-geometry",
    ):
        check(expected in found, f"detected '{expected}'")

    check(settings.last_errors >= 1, "reported at least one error")


def test_autofix() -> None:
    print("test_autofix:")
    reset_scene()
    build_flipped_cube()
    build_loose_ngon()
    settings = bpy.context.scene.asset_validator
    settings.scope = "SCENE"
    enable_all_checks(settings)
    settings.fix_scale = True
    settings.fix_normals = True
    settings.fix_loose = True

    bpy.ops.asset_validator.autofix()
    found = categories(list(bpy.context.scene.objects), settings)

    check("unapplied-scale" not in found, "scale fixed")
    check("inverted-normals" not in found, "normals fixed")
    check("loose-geometry" not in found, "loose geometry removed")
    # These are intentionally NOT auto-fixed:
    check("ngons" in found, "n-gons left untouched (not auto-fixed)")
    check("missing-uv" in found, "missing UV left untouched")


def test_report_files() -> None:
    print("test_report_files:")
    reset_scene()
    build_flipped_cube()
    settings = bpy.context.scene.asset_validator
    settings.scope = "SCENE"
    enable_all_checks(settings)
    with tempfile.TemporaryDirectory() as folder:
        settings.write_report = True
        settings.report_format = "BOTH"
        settings.report_directory = folder
        bpy.ops.asset_validator.validate()
        files = os.listdir(folder)
        check(any(f.endswith(".csv") for f in files), "CSV report written")
        check(any(f.endswith(".html") for f in files), "HTML report written")


def main() -> None:
    print("=" * 60)
    print("Asset Validator - headless test suite")
    print("=" * 60)
    asset_validator.register()
    try:
        test_detection()
        test_autofix()
        test_report_files()
    finally:
        asset_validator.unregister()

    print("=" * 60)
    if _FAILURES:
        print(f"RESULT: {len(_FAILURES)} FAILURE(S)")
        for message in _FAILURES:
            print(f"  - {message}")
        sys.exit(1)
    print("RESULT: ALL TESTS PASSED")


if __name__ == "__main__":
    main()
