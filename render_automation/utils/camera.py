"""Camera framing helpers: bounding boxes, directional views and turntables."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Iterable, List, Tuple

import bpy
from mathutils import Vector

if TYPE_CHECKING:  # pragma: no cover - typing only
    from bpy.types import Object

_BOUNDS_TYPES = {"MESH", "CURVE", "SURFACE", "FONT", "META"}

# Unit direction from the subject center towards the camera, per named view.
VIEW_DIRECTIONS = {
    "front": (0.0, -1.0, 0.0),
    "back": (0.0, 1.0, 0.0),
    "right": (1.0, 0.0, 0.0),
    "left": (-1.0, 0.0, 0.0),
    "top": (0.0, 0.0, 1.0),
    "bottom": (0.0, 0.0, -1.0),
    "perspective": (1.0, -1.0, 0.8),
}


def compute_bounds(objects: Iterable["Object"]) -> Tuple[Vector, float]:
    """Return ``(center, size)`` of the world-space bounds of ``objects``."""
    mins = [math.inf] * 3
    maxs = [-math.inf] * 3
    found = False
    for obj in objects:
        if obj.type not in _BOUNDS_TYPES:
            continue
        for corner in obj.bound_box:
            world = obj.matrix_world @ Vector(corner)
            for i in range(3):
                mins[i] = min(mins[i], world[i])
                maxs[i] = max(maxs[i], world[i])
            found = True

    if not found:
        return Vector((0.0, 0.0, 0.0)), 1.0

    center = Vector(((mins[i] + maxs[i]) / 2.0 for i in range(3)))
    size = max(maxs[i] - mins[i] for i in range(3))
    return center, max(size, 1e-3)


def create_camera(name: str = "RA_TempCamera") -> "Object":
    """Create and link a new camera object, returning it."""
    cam_data = bpy.data.cameras.new(name)
    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    return cam_obj


def aim_camera(
    cam: "Object",
    center: Vector,
    size: float,
    direction: Tuple[float, float, float],
    margin: float = 2.4,
) -> None:
    """Place ``cam`` along ``direction`` looking at ``center`` framing ``size``."""
    dir_vec = Vector(direction)
    if dir_vec.length == 0:
        dir_vec = Vector((0.0, -1.0, 0.0))
    dir_vec.normalize()

    distance = size * margin
    cam.location = center + dir_vec * distance
    look = center - cam.location
    cam.rotation_euler = look.to_track_quat("-Z", "Y").to_euler()


def build_angle_shots(enabled_views: List[str]) -> List[Tuple[str, Tuple[float, float, float]]]:
    """Return ``(label, direction)`` shots for the enabled named views."""
    return [(name, VIEW_DIRECTIONS[name]) for name in enabled_views if name in VIEW_DIRECTIONS]


def build_turntable_shots(
    frames: int, elevation: float = 0.4
) -> List[Tuple[str, Tuple[float, float, float]]]:
    """Return ``(label, direction)`` shots rotating around Z."""
    shots = []
    for i in range(max(frames, 1)):
        angle = 2.0 * math.pi * i / max(frames, 1)
        direction = (math.cos(angle), math.sin(angle), elevation)
        shots.append((f"turntable_{i:03d}", direction))
    return shots
