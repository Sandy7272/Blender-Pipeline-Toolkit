"""Headless tests for the PBR Material Creator add-on.

Run with::

    blender --background --python pbr_material_creator/tests/test_headless.py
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

import pbr_material_creator  # noqa: E402
from pbr_material_creator.utils import naming  # noqa: E402

_FAILURES: list[str] = []


def check(condition: bool, message: str) -> None:
    print(f"  [{'PASS' if condition else 'FAIL'}] {message}")
    if not condition:
        _FAILURES.append(message)


def make_texture(folder: str, filename: str, size: int = 64) -> None:
    """Write a real PNG of the given square size into ``folder``."""
    image = bpy.data.images.new("_tmp", size, size)
    image.filepath_raw = os.path.join(folder, filename)
    image.file_format = "PNG"
    image.save()
    bpy.data.images.remove(image)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def test_classify() -> None:
    print("test_classify:")
    cases = {
        "Wood_BaseColor_2K.png": ("Wood", "BASE_COLOR"),
        "TilesWhite_NRM.jpg": ("TilesWhite", "NORMAL"),
        "RockAlbedo.png": ("Rock", "BASE_COLOR"),
        "Metal_Metalness.png": ("Metal", "METALLIC"),
        "Bricks_Roughness_4K.tif": ("Bricks", "ROUGHNESS"),
        "Ground_AmbientOcclusion.png": ("Ground", "AO"),
    }
    for filename, (exp_base, exp_type) in cases.items():
        base, map_type = naming.classify(filename)
        check(map_type == exp_type, f"{filename} -> map {map_type} (expected {exp_type})")
        check(base == exp_base, f"{filename} -> base '{base}' (expected '{exp_base}')")
    check(naming.classify("thumbnail_preview.png")[1] is None, "non-map file ignored")


def test_create_full_set() -> None:
    print("test_create_full_set:")
    reset_scene()
    with tempfile.TemporaryDirectory() as folder:
        for suffix in ("BaseColor", "Normal", "Roughness", "Metallic", "AO", "Height"):
            make_texture(folder, f"Rock_{suffix}.png", size=64)

        settings = bpy.context.scene.pbr_material_creator
        settings.texture_folder = folder
        settings.displacement_mode = "BUMP"

        result = bpy.ops.pbr_material_creator.create()
        check(result == {"FINISHED"}, "create returns FINISHED")
        check("Rock" in bpy.data.materials, "material 'Rock' created")

        mat = bpy.data.materials["Rock"]
        nodes = mat.node_tree.nodes
        node_types = [n.type for n in nodes]
        check("BSDF_PRINCIPLED" in node_types, "has Principled BSDF")
        check("NORMAL_MAP" in node_types, "has Normal Map node")
        check("BUMP" in node_types, "has Bump node for height")

        image_nodes = [n for n in nodes if n.type == "TEX_IMAGE"]
        check(len(image_nodes) == 6, f"6 image nodes wired (got {len(image_nodes)})")

        bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
        check(bsdf.inputs["Base Color"].is_linked, "Base Color is linked")
        check(bsdf.inputs["Normal"].is_linked, "Normal is linked")

        # Color space correctness.
        base_node = next(n for n in image_nodes if n.label == "BASE_COLOR")
        rough_node = next(n for n in image_nodes if n.label == "ROUGHNESS")
        check(base_node.image.colorspace_settings.name == "sRGB", "base color is sRGB")
        check(
            rough_node.image.colorspace_settings.name == "Non-Color",
            "roughness is Non-Color",
        )


def test_validate_and_assign() -> None:
    print("test_validate_and_assign:")
    reset_scene()
    with tempfile.TemporaryDirectory() as folder:
        # Missing Normal + a non-power-of-two map to trigger warnings.
        make_texture(folder, "Panel_BaseColor.png", size=64)
        make_texture(folder, "Panel_Roughness.png", size=100)

        settings = bpy.context.scene.pbr_material_creator
        settings.texture_folder = folder

        bpy.ops.pbr_material_creator.validate()
        warnings = settings.last_warnings
        check("missing Normal" in warnings, "validate flags missing Normal")
        check("non power-of-two" in warnings, "validate flags non-power-of-two")

        # Now create and assign to a selected object.
        bpy.ops.mesh.primitive_cube_add()
        cube = bpy.context.active_object
        cube.select_set(True)
        settings.assign_to_selected = True
        bpy.ops.pbr_material_creator.create()
        check(len(cube.data.materials) > 0, "material assigned to selected cube")
        check(cube.data.materials[0].name == "Panel", "assigned material is 'Panel'")


def main() -> None:
    print("=" * 60)
    print("PBR Material Creator - headless test suite")
    print("=" * 60)
    pbr_material_creator.register()
    try:
        test_classify()
        test_create_full_set()
        test_validate_and_assign()
    finally:
        pbr_material_creator.unregister()

    print("=" * 60)
    if _FAILURES:
        print(f"RESULT: {len(_FAILURES)} FAILURE(S)")
        for message in _FAILURES:
            print(f"  - {message}")
        sys.exit(1)
    print("RESULT: ALL TESTS PASSED")


if __name__ == "__main__":
    main()
