"""Headless tests for the Scene Builder add-on.

Run with::

    blender --background --python scene_builder/tests/test_headless.py
"""

from __future__ import annotations

import os
import sys

import bpy

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_ADDON_PARENT = os.path.dirname(os.path.dirname(_THIS_DIR))
if _ADDON_PARENT not in sys.path:
    sys.path.insert(0, _ADDON_PARENT)

import scene_builder  # noqa: E402
from scene_builder.utils.builders import BUILD_COLLECTION  # noqa: E402

_FAILURES: list[str] = []


def check(condition: bool, message: str) -> None:
    print(f"  [{'PASS' if condition else 'FAIL'}] {message}")
    if not condition:
        _FAILURES.append(message)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_cube_add()


def build_collection():
    return bpy.data.collections.get(BUILD_COLLECTION)


def objects_of_type(t: str):
    coll = build_collection()
    return [o for o in coll.objects if o.type == t] if coll else []


def test_build_studio() -> None:
    print("test_build_studio:")
    reset_scene()
    settings = bpy.context.scene.scene_builder
    settings.preset = "STUDIO"
    settings.include_camera = True
    settings.include_ground = True
    settings.view_transform = "AgX"

    result = bpy.ops.scene_builder.build()
    check(result == {"FINISHED"}, "build returns FINISHED")
    check(build_collection() is not None, "SceneBuilder collection created")
    check(len(objects_of_type("LIGHT")) >= 3, "3-point lighting created")
    check(len(objects_of_type("CAMERA")) == 1, "camera created")
    check(bpy.context.scene.camera is not None, "scene camera assigned")
    check(any(o.name.startswith("Ground") for o in objects_of_type("MESH")),
          "ground plane created")
    check(bpy.context.scene.world is not None, "world created")
    check(bpy.context.scene.view_settings.view_transform == "AgX",
          "view transform applied")


def test_replace() -> None:
    print("test_replace:")
    reset_scene()
    settings = bpy.context.scene.scene_builder
    settings.preset = "STUDIO"
    settings.replace_existing = True
    bpy.ops.scene_builder.build()
    first = len(objects_of_type("LIGHT"))
    bpy.ops.scene_builder.build()
    second = len(objects_of_type("LIGHT"))
    check(first == second, f"replace keeps light count stable ({first} == {second})")


def test_clear() -> None:
    print("test_clear:")
    reset_scene()
    settings = bpy.context.scene.scene_builder
    settings.preset = "STUDIO"
    bpy.ops.scene_builder.build()
    check(len(build_collection().objects) > 0, "objects exist before clear")
    bpy.ops.scene_builder.clear()
    check(len(build_collection().objects) == 0, "build cleared")


def test_sun_preset() -> None:
    print("test_sun_preset:")
    reset_scene()
    settings = bpy.context.scene.scene_builder
    settings.preset = "SUN"
    bpy.ops.scene_builder.build()
    suns = [o for o in objects_of_type("LIGHT") if o.data.type == "SUN"]
    check(len(suns) == 1, "sun lamp created for outdoor preset")


def main() -> None:
    print("=" * 60)
    print("Scene Builder - headless test suite")
    print("=" * 60)
    scene_builder.register()
    try:
        test_build_studio()
        test_replace()
        test_clear()
        test_sun_preset()
    finally:
        scene_builder.unregister()

    print("=" * 60)
    if _FAILURES:
        print(f"RESULT: {len(_FAILURES)} FAILURE(S)")
        for message in _FAILURES:
            print(f"  - {message}")
        sys.exit(1)
    print("RESULT: ALL TESTS PASSED")


if __name__ == "__main__":
    main()
