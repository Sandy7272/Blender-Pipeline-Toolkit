"""Headless tests for the Three.js Export Toolkit add-on.

Run with::

    blender --background --python threejs_export/tests/test_headless.py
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

import threejs_export  # noqa: E402

_FAILURES: list[str] = []


def check(condition: bool, message: str) -> None:
    print(f"  [{'PASS' if condition else 'FAIL'}] {message}")
    if not condition:
        _FAILURES.append(message)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_monkey_add()


def is_glb(path: str) -> bool:
    try:
        with open(path, "rb") as handle:
            return handle.read(4) == b"glTF"
    except OSError:
        return False


def read(path: str) -> str:
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


def test_export_with_draco_and_viewer() -> None:
    print("test_export_with_draco_and_viewer:")
    with tempfile.TemporaryDirectory() as folder:
        reset_scene()
        settings = bpy.context.scene.threejs_export
        settings.scope = "SCENE"
        settings.export_folder = folder
        settings.base_name = "suzanne"
        settings.use_draco = True
        settings.generate_viewer = True
        settings.generate_readme = True

        result = bpy.ops.threejs_export.export()
        check(result == {"FINISHED"}, "export returns FINISHED")

        glb = os.path.join(folder, "suzanne.glb")
        check(is_glb(glb), "valid GLB written (glTF magic)")

        viewer_path = os.path.join(folder, "viewer.html")
        check(os.path.exists(viewer_path), "viewer.html written")
        html = read(viewer_path)
        check("GLTFLoader" in html, "viewer uses GLTFLoader")
        check("DRACOLoader" in html, "viewer sets up DRACOLoader")
        check("suzanne.glb" in html, "viewer references the GLB by name")

        readme = os.path.join(folder, "README.md")
        check(os.path.exists(readme), "README written")
        check("gltf-transform" in read(readme), "README documents meshopt/KTX2")


def test_export_no_draco() -> None:
    print("test_export_no_draco:")
    with tempfile.TemporaryDirectory() as folder:
        reset_scene()
        settings = bpy.context.scene.threejs_export
        settings.scope = "SCENE"
        settings.export_folder = folder
        settings.base_name = "plain"
        settings.use_draco = False
        settings.generate_viewer = False
        settings.generate_readme = False

        bpy.ops.threejs_export.export()
        check(is_glb(os.path.join(folder, "plain.glb")), "valid GLB without Draco")
        check(not os.path.exists(os.path.join(folder, "viewer.html")),
              "viewer not written when disabled")


def main() -> None:
    print("=" * 60)
    print("Three.js Export Toolkit - headless test suite")
    print("=" * 60)
    threejs_export.register()
    try:
        test_export_with_draco_and_viewer()
        test_export_no_draco()
    finally:
        threejs_export.unregister()

    print("=" * 60)
    if _FAILURES:
        print(f"RESULT: {len(_FAILURES)} FAILURE(S)")
        for message in _FAILURES:
            print(f"  - {message}")
        sys.exit(1)
    print("RESULT: ALL TESTS PASSED")


if __name__ == "__main__":
    main()
