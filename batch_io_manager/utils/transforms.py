"""Post-import transform helpers."""

from __future__ import annotations

from typing import TYPE_CHECKING

import bpy

from .logging_setup import get_logger

if TYPE_CHECKING:  # pragma: no cover - typing only
    from bpy.types import Context, Object

_LOG = get_logger()


def move_to_origin(obj: "Object") -> None:
    """Reset an object's location to the world origin."""
    obj.location = (0.0, 0.0, 0.0)


def apply_transforms(
    context: "Context",
    obj: "Object",
    location: bool,
    rotation: bool,
    scale: bool,
) -> bool:
    """Apply transform components to a mesh object (multi-user meshes skipped)."""
    if obj.type != "MESH" or not (location or rotation or scale):
        return False
    if obj.data.users > 1:
        return False
    override = {
        "active_object": obj,
        "object": obj,
        "selected_objects": [obj],
        "selected_editable_objects": [obj],
    }
    try:
        with context.temp_override(**override):
            bpy.ops.object.transform_apply(
                location=location, rotation=rotation, scale=scale
            )
    except RuntimeError as exc:
        _LOG.warning("Transform apply failed for %s: %s", obj.name, exc)
        return False
    return True


def move_to_collection(context: "Context", objects, collection_name: str) -> None:
    """Move ``objects`` into a (new or existing) collection by name."""
    collection = bpy.data.collections.get(collection_name)
    if collection is None:
        collection = bpy.data.collections.new(collection_name)
        context.scene.collection.children.link(collection)
    for obj in objects:
        for existing in list(obj.users_collection):
            existing.objects.unlink(obj)
        collection.objects.link(obj)
