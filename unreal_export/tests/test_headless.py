"""Headless tests for the Unreal Export Toolkit add-on.

Run with::

    blender --background --python unreal_export/tests/test_headless.py
"""

from __future__ import annotations

import os
import sys
import tempfile

import bpy

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_ADDON_PARENT = os.path.dirname(os.path.dirname(_THIS_DIR))
if _ADDON_PARENT not in sys.path:
    sys.path.insert(0, _ADDON_PARENT)

import unreal_export  # noqa: E402
from unreal_export.utils import naming  # noqa: E402

_FAILURES: list[str] = []


def check(condition: bool, message: str) -> None:
    print(f"  [{'PASS' if condition else 'FAIL'}] {message}")
    if not condition:
        _FAILURES.append(message)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def add_cube(name: str):
    bpy.ops.mesh.primitive_cube_add()
    obj = bpy.context.active_object
    obj.name = name
    return obj


def test_naming_idempotent() -> None:
    print("test_naming_idempotent:")
    reset_scene()
    obj = add_cube("Barrel")
    check(naming.unreal_name(obj) == "SM_Barrel", "static mesh gets SM_ prefix")
    obj.name = "SM_Barrel"
    check(naming.unreal_name(obj) == "SM_Barrel", "prefix not stacked on re-run")


def test_prepare() -> None:
    print("test_prepare:")
    reset_scene()
    cube = add_cube("Crate")
    cube.scale = (2.0, 2.0, 2.0)
    cube.select_set(True)

    settings = bpy.context.scene.unreal_export
    settings.scope = "SELECTED"
    settings.rename_convention = True
    settings.apply_transforms = True
    settings.generate_collision = True

    result = bpy.ops.unreal_export.prepare()
    check(result == {"FINISHED"}, "prepare returns FINISHED")
    check("SM_Crate" in bpy.data.objects, "renamed to SM_Crate")

    sm = bpy.data.objects["SM_Crate"]
    check(all(abs(s - 1.0) < 1e-5 for s in sm.scale), "scale applied")
    ucx = bpy.data.objects.get("UCX_SM_Crate_00")
    check(ucx is not None, "UCX collision object created")
    if ucx is not None:
        check(len(ucx.data.vertices) == 8, f"convex hull of cube has 8 verts (got {len(ucx.data.vertices)})")


def test_export() -> None:
    print("test_export:")
    reset_scene()
    cube = add_cube("Prop")
    cube.select_set(True)
    settings = bpy.context.scene.unreal_export
    settings.scope = "SELECTED"
    settings.rename_convention = True
    settings.generate_collision = True
    settings.apply_transforms = False
    bpy.ops.unreal_export.prepare()

    with tempfile.TemporaryDirectory() as folder:
        settings.export_format = "FBX"
        settings.one_file_per_object = True
        settings.write_import_json = True
        settings.export_folder = folder
        # Select the prepared mesh + its collision.
        for obj in bpy.context.view_layer.objects:
            obj.select_set(obj.name.startswith("SM_Prop") or obj.name.startswith("UCX_"))

        result = bpy.ops.unreal_export.export()
        check(result == {"FINISHED"}, "export returns FINISHED")
        check(os.path.exists(os.path.join(folder, "SM_Prop.fbx")), "FBX written")
        check(os.path.exists(os.path.join(folder, "SM_Prop_import.json")),
              "import JSON written")


def main() -> None:
    print("=" * 60)
    print("Unreal Export Toolkit - headless test suite")
    print("=" * 60)
    unreal_export.register()
    try:
        test_naming_idempotent()
        test_prepare()
        test_export()
    finally:
        unreal_export.unregister()

    print("=" * 60)
    if _FAILURES:
        print(f"RESULT: {len(_FAILURES)} FAILURE(S)")
        for message in _FAILURES:
            print(f"  - {message}")
        sys.exit(1)
    print("RESULT: ALL TESTS PASSED")


if __name__ == "__main__":
    main()
