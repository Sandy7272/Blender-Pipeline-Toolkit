"""Headless tests for the Pipeline Dashboard add-on.

Run with::

    blender --background --python pipeline_dashboard/tests/test_headless.py
"""

from __future__ import annotations

import os
import sys

import bpy

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_ADDON_PARENT = os.path.dirname(os.path.dirname(_THIS_DIR))
if _ADDON_PARENT not in sys.path:
    sys.path.insert(0, _ADDON_PARENT)

import pipeline_dashboard  # noqa: E402
from pipeline_dashboard.utils import integration  # noqa: E402

_FAILURES: list[str] = []


def check(condition: bool, message: str) -> None:
    print(f"  [{'PASS' if condition else 'FAIL'}] {message}")
    if not condition:
        _FAILURES.append(message)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_cube_add()


def _validator_tool():
    return next(t for t in integration.TOOLS if t.key == "asset_validator")


def test_stats() -> None:
    print("test_stats:")
    reset_scene()
    result = bpy.ops.pipeline_dashboard.refresh_stats()
    check(result == {"FINISHED"}, "refresh_stats returns FINISHED")
    settings = bpy.context.scene.pipeline_dashboard
    check(settings.stats_valid, "stats marked valid")
    check(settings.stat_objects >= 1, "counted at least one object")
    check(settings.stat_triangles > 0, "counted triangles")


def test_detection() -> None:
    print("test_detection:")
    tool = _validator_tool()
    check(not integration.is_installed(tool), "validator detected as NOT installed initially")
    before = integration.installed_count()

    import asset_validator
    asset_validator.register()
    try:
        check(integration.is_installed(tool), "validator detected after registering")
        check(integration.installed_count() == before + 1, "installed count incremented")
    finally:
        asset_validator.unregister()

    check(not integration.is_installed(tool), "validator detected as gone after unregister")


def test_about() -> None:
    print("test_about:")
    result = bpy.ops.pipeline_dashboard.about()
    check(result == {"FINISHED"}, "about returns FINISHED")


def main() -> None:
    print("=" * 60)
    print("Pipeline Dashboard - headless test suite")
    print("=" * 60)
    pipeline_dashboard.register()
    try:
        test_stats()
        test_detection()
        test_about()
    finally:
        pipeline_dashboard.unregister()

    print("=" * 60)
    if _FAILURES:
        print(f"RESULT: {len(_FAILURES)} FAILURE(S)")
        for message in _FAILURES:
            print(f"  - {message}")
        sys.exit(1)
    print("RESULT: ALL TESTS PASSED")


if __name__ == "__main__":
    main()
