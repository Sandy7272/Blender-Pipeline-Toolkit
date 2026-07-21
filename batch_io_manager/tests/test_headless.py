"""Headless tests for the Batch I/O Manager add-on.

Run with::

    blender --background --python batch_io_manager/tests/test_headless.py
"""

from __future__ import annotations

import glob
import os
import sys
import tempfile

import bpy

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_ADDON_PARENT = os.path.dirname(os.path.dirname(_THIS_DIR))
if _ADDON_PARENT not in sys.path:
    sys.path.insert(0, _ADDON_PARENT)

import batch_io_manager  # noqa: E402

_FAILURES: list[str] = []


def check(condition: bool, message: str) -> None:
    print(f"  [{'PASS' if condition else 'FAIL'}] {message}")
    if not condition:
        _FAILURES.append(message)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def add_cube(name: str, location=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=location)
    obj = bpy.context.active_object
    obj.name = name
    return obj


def mesh_count() -> int:
    return sum(1 for o in bpy.context.scene.objects if o.type == "MESH")


def test_roundtrip(fmt: str, ext: str) -> None:
    print(f"test_roundtrip[{fmt}]:")
    with tempfile.TemporaryDirectory() as folder:
        # Export
        reset_scene()
        add_cube("Box")
        settings = bpy.context.scene.batch_io_manager
        settings.export_scope = "SELECTED"
        settings.export_format = fmt
        settings.export_mode = "COMBINED"
        settings.export_folder = folder
        settings.export_basename = "roundtrip"
        bpy.context.view_layer.objects.active.select_set(True)

        result = bpy.ops.batch_io_manager.export_batch()
        check(result == {"FINISHED"}, f"{fmt} export returns FINISHED")
        out_file = os.path.join(folder, f"roundtrip{ext}")
        check(os.path.exists(out_file), f"{fmt} file written ({os.path.basename(out_file)})")

        # Import back into an empty scene
        reset_scene()
        settings = bpy.context.scene.batch_io_manager
        for prop in ("imp_fbx", "imp_obj", "imp_gltf", "imp_stl", "imp_ply", "imp_usd", "imp_abc"):
            setattr(settings, prop, False)
        setattr(settings, f"imp_{fmt.lower().replace('glb', 'gltf')}", True)
        settings.import_folder = folder
        settings.auto_collection = True

        result = bpy.ops.batch_io_manager.import_batch()
        check(result == {"FINISHED"}, f"{fmt} import returns FINISHED")
        check(mesh_count() >= 1, f"{fmt} import produced a mesh (got {mesh_count()})")


def test_per_object_export() -> None:
    print("test_per_object_export:")
    with tempfile.TemporaryDirectory() as folder:
        reset_scene()
        add_cube("Alpha", location=(0, 0, 0))
        add_cube("Beta", location=(3, 0, 0))
        for obj in bpy.context.scene.objects:
            obj.select_set(True)

        settings = bpy.context.scene.batch_io_manager
        settings.export_scope = "SELECTED"
        settings.export_format = "PLY"
        settings.export_mode = "PER_OBJECT"
        settings.export_folder = folder

        bpy.ops.batch_io_manager.export_batch()
        files = sorted(os.path.basename(f) for f in glob.glob(os.path.join(folder, "*.ply")))
        check(files == ["Alpha.ply", "Beta.ply"], f"one file per object (got {files})")


def test_collection_grouping() -> None:
    print("test_collection_grouping:")
    with tempfile.TemporaryDirectory() as folder:
        reset_scene()
        add_cube("Widget")
        bpy.context.view_layer.objects.active.select_set(True)
        settings = bpy.context.scene.batch_io_manager
        settings.export_format = "OBJ"
        settings.export_folder = folder
        settings.export_basename = "Widget"
        bpy.ops.batch_io_manager.export_batch()

        reset_scene()
        settings = bpy.context.scene.batch_io_manager
        for prop in ("imp_fbx", "imp_gltf", "imp_stl", "imp_ply", "imp_usd", "imp_abc"):
            setattr(settings, prop, False)
        settings.imp_obj = True
        settings.import_folder = folder
        settings.auto_collection = True
        bpy.ops.batch_io_manager.import_batch()
        check("Widget" in bpy.data.collections, "auto-collection named after file created")


def main() -> None:
    print("=" * 60)
    print("Batch I/O Manager - headless test suite")
    print("=" * 60)
    batch_io_manager.register()
    try:
        test_roundtrip("OBJ", ".obj")
        test_roundtrip("PLY", ".ply")
        test_roundtrip("GLB", ".glb")
        test_per_object_export()
        test_collection_grouping()
    finally:
        batch_io_manager.unregister()

    print("=" * 60)
    if _FAILURES:
        print(f"RESULT: {len(_FAILURES)} FAILURE(S)")
        for message in _FAILURES:
            print(f"  - {message}")
        sys.exit(1)
    print("RESULT: ALL TESTS PASSED")


if __name__ == "__main__":
    main()
