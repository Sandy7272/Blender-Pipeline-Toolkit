"""Object and scene level cleanup operations.

These helpers operate on ``bpy.data`` collections and, where an operator is
unavoidable (applying transforms), use ``context.temp_override`` so the code
remains valid in Blender 4.x and works headlessly.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Iterable, List

import bpy

from .logging_setup import get_logger

if TYPE_CHECKING:  # pragma: no cover - typing only
    from bpy.types import Context, Object

_LOG = get_logger()

# Matches Blender's automatic duplicate suffix, e.g. "Material.001".
_DUPLICATE_SUFFIX = re.compile(r"^(.*)\.\d{3}$")


def iter_mesh_objects(objects: Iterable["Object"]) -> List["Object"]:
    """Return only the mesh objects from an iterable."""
    return [obj for obj in objects if obj.type == "MESH"]


def delete_objects_of_type(objects: Iterable["Object"], obj_type: str) -> int:
    """Delete every object of ``obj_type`` from the given iterable.

    Returns the number of objects removed.
    """
    targets = [obj for obj in objects if obj.type == obj_type]
    return _remove_objects(targets)


def delete_hidden_meshes(objects: Iterable["Object"]) -> int:
    """Delete mesh objects that are hidden in the viewport or render."""
    targets = [
        obj
        for obj in objects
        if obj.type == "MESH" and (obj.hide_get() or obj.hide_render)
    ]
    return _remove_objects(targets)


def delete_empties(objects: Iterable["Object"]) -> int:
    """Delete empty objects that have no children."""
    targets = [
        obj for obj in objects if obj.type == "EMPTY" and not obj.children
    ]
    return _remove_objects(targets)


def _remove_objects(targets: List["Object"]) -> int:
    removed = 0
    for obj in targets:
        try:
            bpy.data.objects.remove(obj, do_unlink=True)
            removed += 1
        except (RuntimeError, ReferenceError) as exc:  # pragma: no cover - defensive
            _LOG.warning("Could not remove object: %s", exc)
    return removed


def merge_duplicate_materials() -> int:
    """Remap ``Name.NNN`` duplicate materials onto their base material.

    Returns the number of duplicate material data-blocks removed.
    """
    materials = bpy.data.materials
    base_by_name = {
        mat.name: mat
        for mat in materials
        if _DUPLICATE_SUFFIX.match(mat.name) is None
    }

    removed = 0
    for mat in list(materials):
        match = _DUPLICATE_SUFFIX.match(mat.name)
        if match is None:
            continue
        base = base_by_name.get(match.group(1))
        if base is None or base == mat:
            continue
        mat.user_remap(base)
        try:
            materials.remove(mat)
            removed += 1
        except (RuntimeError, ReferenceError) as exc:  # pragma: no cover - defensive
            _LOG.warning("Could not remove duplicate material: %s", exc)
    return removed


def apply_transforms(
    context: "Context",
    obj: "Object",
    location: bool,
    rotation: bool,
    scale: bool,
) -> bool:
    """Apply the requested transform components to a mesh object.

    Multi-user meshes are skipped because their transforms cannot be applied
    without affecting other users. Returns ``True`` if a transform was applied.
    """
    if obj.type != "MESH" or not (location or rotation or scale):
        return False
    if obj.data.users > 1:
        _LOG.debug("Skipping transform apply on multi-user mesh: %s", obj.name)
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


def apply_modifiers(context: "Context", obj: "Object") -> int:
    """Apply every enabled modifier on a mesh object.

    Returns the number of modifiers applied. Multi-user meshes are skipped.
    """
    if obj.type != "MESH" or not obj.modifiers:
        return 0
    if obj.data.users > 1:
        _LOG.debug("Skipping modifier apply on multi-user mesh: %s", obj.name)
        return 0

    applied = 0
    override = {"active_object": obj, "object": obj}
    for modifier in list(obj.modifiers):
        if not modifier.show_viewport:
            continue
        try:
            with context.temp_override(**override):
                bpy.ops.object.modifier_apply(modifier=modifier.name)
            applied += 1
        except RuntimeError as exc:
            _LOG.warning(
                "Could not apply modifier %s on %s: %s",
                modifier.name,
                obj.name,
                exc,
            )
    return applied


def has_unapplied_scale(obj: "Object", tolerance: float = 1e-4) -> bool:
    """Return ``True`` if the object's scale differs from 1.0 on any axis."""
    return any(abs(component - 1.0) > tolerance for component in obj.scale)
