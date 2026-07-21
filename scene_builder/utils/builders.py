"""Procedural scene setups (lighting, world, ground, camera).

Everything is generated from scratch via the Python API - no external HDRIs or
asset files - so the presets work in any Blender install and are fully testable.
All created objects live in a dedicated ``SceneBuilder`` collection so they can
be cleared in one click.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, List, Tuple

import bmesh
import bpy
from mathutils import Vector

from .logging_setup import get_logger

if TYPE_CHECKING:  # pragma: no cover - typing only
    from bpy.types import Collection, Context, Object

_LOG = get_logger()

BUILD_COLLECTION = "SceneBuilder"

PRESETS = (
    ("STUDIO", "Studio (3-Point)", "Neutral 3-point lighting with a backdrop"),
    ("PRODUCT", "Product", "Soft key + fill and a sweep backdrop"),
    ("SUN", "Outdoor Sun", "Sun lamp with a procedural sky"),
    ("OVERCAST", "Overcast", "Soft, even dome-style lighting"),
    ("NIGHT", "Night", "Dim key with cool rim lights"),
)


# --- Collection management -----------------------------------------------------

def ensure_collection(context: "Context") -> "Collection":
    coll = bpy.data.collections.get(BUILD_COLLECTION)
    if coll is None:
        coll = bpy.data.collections.new(BUILD_COLLECTION)
        context.scene.collection.children.link(coll)
    return coll


def clear_build(context: "Context") -> int:
    """Remove all objects created by the builder. Returns count removed."""
    coll = bpy.data.collections.get(BUILD_COLLECTION)
    if coll is None:
        return 0
    removed = 0
    for obj in list(coll.objects):
        data = obj.data
        data_type = obj.type
        bpy.data.objects.remove(obj, do_unlink=True)
        removed += 1
        # Purge now-orphan datablocks.
        if data is not None and data.users == 0:
            if data_type == "LIGHT":
                bpy.data.lights.remove(data)
            elif data_type == "CAMERA":
                bpy.data.cameras.remove(data)
            elif data_type == "MESH":
                bpy.data.meshes.remove(data)
    return removed


# --- Primitive builders --------------------------------------------------------

def _aim_at(obj: "Object", target: Vector) -> None:
    direction = target - obj.location
    if direction.length > 0:
        obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def add_area_light(
    coll: "Collection",
    name: str,
    location: Tuple[float, float, float],
    energy: float,
    size: float,
    target: Vector,
    color: Tuple[float, float, float] = (1.0, 1.0, 1.0),
) -> "Object":
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.size = size
    data.color = color
    obj = bpy.data.objects.new(name, data)
    obj.location = location
    coll.objects.link(obj)
    _aim_at(obj, target)
    return obj


def add_sun(coll: "Collection", name: str, energy: float, elevation_deg: float,
            azimuth_deg: float = 45.0) -> "Object":
    data = bpy.data.lights.new(name, "SUN")
    data.energy = energy
    obj = bpy.data.objects.new(name, data)
    coll.objects.link(obj)
    elevation = math.radians(90.0 - elevation_deg)
    azimuth = math.radians(azimuth_deg)
    obj.rotation_euler = (elevation, 0.0, azimuth)
    return obj


def add_ground(coll: "Collection", size: float, shadow_catcher: bool) -> "Object":
    mesh = bpy.data.meshes.new("Ground")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Ground", mesh)
    coll.objects.link(obj)
    if shadow_catcher and hasattr(obj, "is_shadow_catcher"):
        obj.is_shadow_catcher = True
    return obj


def add_camera(context: "Context", coll: "Collection", target: Vector) -> "Object":
    data = bpy.data.cameras.new("SceneCamera")
    obj = bpy.data.objects.new("SceneCamera", data)
    obj.location = target + Vector((7.0, -7.0, 4.0))
    coll.objects.link(obj)
    _aim_at(obj, target)
    context.scene.camera = obj
    return obj


def set_world(context: "Context", color: Tuple[float, float, float, float],
              strength: float) -> None:
    scene = context.scene
    world = scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg is None:
        bg = world.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = color
    bg.inputs["Strength"].default_value = strength


def set_view_transform(context: "Context", transform: str) -> None:
    view = context.scene.view_settings
    try:
        view.view_transform = transform
    except TypeError:  # pragma: no cover - transform not available
        _LOG.warning("View transform '%s' unavailable", transform)


# --- Presets -------------------------------------------------------------------

def _build_studio(context, coll, target, k) -> List["Object"]:
    objs = [
        add_area_light(coll, "Key", (5, -5, 6), 1200 * k, 3.0, target),
        add_area_light(coll, "Fill", (-6, -2, 4), 400 * k, 5.0, target),
        add_area_light(coll, "Rim", (0, 6, 5), 800 * k, 2.0, target),
    ]
    set_world(context, (0.05, 0.05, 0.05, 1.0), 1.0)
    return objs


def _build_product(context, coll, target, k) -> List["Object"]:
    objs = [
        add_area_light(coll, "Softbox_Key", (4, -4, 6), 1500 * k, 4.0, target),
        add_area_light(coll, "Softbox_Fill", (-5, -3, 3), 600 * k, 6.0, target),
    ]
    set_world(context, (0.8, 0.8, 0.8, 1.0), 0.5)
    return objs


def _build_sun(context, coll, target, k) -> List["Object"]:
    objs = [add_sun(coll, "Sun", 4.0 * k, elevation_deg=35.0)]
    set_world(context, (0.35, 0.5, 0.75, 1.0), 1.2)  # sky-ish blue
    return objs


def _build_overcast(context, coll, target, k) -> List["Object"]:
    objs = [
        add_area_light(coll, "Dome_1", (0, 0, 9), 900 * k, 12.0, target),
        add_area_light(coll, "Dome_Fill", (0, -6, 5), 300 * k, 10.0, target),
    ]
    set_world(context, (0.6, 0.62, 0.65, 1.0), 1.0)
    return objs


def _build_night(context, coll, target, k) -> List["Object"]:
    objs = [
        add_area_light(coll, "Key", (5, -4, 5), 300 * k, 2.0, target, color=(0.8, 0.85, 1.0)),
        add_area_light(coll, "Rim_L", (-5, 5, 4), 600 * k, 1.0, target, color=(0.4, 0.6, 1.0)),
        add_area_light(coll, "Rim_R", (5, 5, 4), 600 * k, 1.0, target, color=(1.0, 0.5, 0.4)),
    ]
    set_world(context, (0.01, 0.01, 0.03, 1.0), 1.0)
    return objs


_DISPATCH = {
    "STUDIO": _build_studio,
    "PRODUCT": _build_product,
    "SUN": _build_sun,
    "OVERCAST": _build_overcast,
    "NIGHT": _build_night,
}


def build_preset(context: "Context", preset: str, target: Vector, settings) -> int:
    """Build ``preset`` and return the number of objects created."""
    coll = ensure_collection(context)
    builder = _DISPATCH.get(preset, _build_studio)
    objects = builder(context, coll, target, settings.light_strength)

    if settings.include_ground:
        objects.append(add_ground(coll, settings.ground_size, settings.shadow_catcher))
    if settings.include_camera:
        objects.append(add_camera(context, coll, target))

    set_view_transform(context, settings.view_transform)
    _LOG.info("Built preset '%s' with %d object(s)", preset, len(objects))
    return len(objects)
