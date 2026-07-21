"""Headless tests for the Render Automation add-on.

Run with::

    blender --background --python render_automation/tests/test_headless.py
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

import render_automation  # noqa: E402

_FAILURES: list[str] = []


def check(condition: bool, message: str) -> None:
    print(f"  [{'PASS' if condition else 'FAIL'}] {message}")
    if not condition:
        _FAILURES.append(message)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_cube_add()


def base_settings(folder: str):
    settings = bpy.context.scene.render_automation
    settings.scope = "SCENE"
    settings.engine = "WORKBENCH"
    settings.resolution = "512"
    settings.file_format = "PNG"
    settings.output_folder = folder
    settings.base_name = "shot"
    return settings


def test_angles() -> None:
    print("test_angles:")
    with tempfile.TemporaryDirectory() as folder:
        reset_scene()
        settings = base_settings(folder)
        settings.mode = "ANGLES"
        for prop in ("view_front", "view_back", "view_right", "view_left",
                     "view_top", "view_bottom", "view_perspective"):
            setattr(settings, prop, False)
        settings.view_front = True
        settings.view_right = True
        settings.view_top = True

        result = bpy.ops.render_automation.render()
        check(result == {"FINISHED"}, "angles render returns FINISHED")
        for view in ("front", "right", "top"):
            path = os.path.join(folder, f"shot_{view}.png")
            check(os.path.exists(path), f"rendered shot_{view}.png")
        check(not os.path.exists(os.path.join(folder, "shot_back.png")),
              "disabled view not rendered")


def test_turntable() -> None:
    print("test_turntable:")
    with tempfile.TemporaryDirectory() as folder:
        reset_scene()
        settings = base_settings(folder)
        settings.mode = "TURNTABLE"
        settings.turntable_frames = 3

        bpy.ops.render_automation.render()
        files = sorted(glob.glob(os.path.join(folder, "shot_turntable_*.png")))
        check(len(files) == 3, f"3 turntable frames rendered (got {len(files)})")


def test_cleanup_and_restore() -> None:
    print("test_cleanup_and_restore:")
    with tempfile.TemporaryDirectory() as folder:
        reset_scene()
        original_engine = bpy.context.scene.render.engine
        cameras_before = len(bpy.data.cameras)
        settings = base_settings(folder)
        settings.mode = "ANGLES"

        bpy.ops.render_automation.render()

        check(bpy.context.scene.render.engine == original_engine,
              "render engine restored after job")
        check(len(bpy.data.cameras) == cameras_before,
              "temporary camera removed after job")


def main() -> None:
    print("=" * 60)
    print("Render Automation - headless test suite")
    print("=" * 60)
    render_automation.register()
    try:
        test_angles()
        test_turntable()
        test_cleanup_and_restore()
    finally:
        render_automation.unregister()

    print("=" * 60)
    if _FAILURES:
        print(f"RESULT: {len(_FAILURES)} FAILURE(S)")
        for message in _FAILURES:
            print(f"  - {message}")
        sys.exit(1)
    print("RESULT: ALL TESTS PASSED")


if __name__ == "__main__":
    main()
