"""Validation checks for meshes and objects.

Each check returns a list of :class:`Issue`. Checks that need connectivity data
(non-manifold, loose, zero-area, inverted normals) share a single ``bmesh`` per
object built by :func:`validate_objects` for efficiency.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING, Iterable, List

import bmesh

if TYPE_CHECKING:  # pragma: no cover - typing only
    from bmesh.types import BMesh
    from bpy.types import Object

ERROR = "ERROR"
WARNING = "WARNING"
INFO = "INFO"

_DEFAULT_NAMES = re.compile(
    r"^(Cube|Sphere|Plane|Cylinder|Cone|Torus|Icosphere|Grid|Circle|"
    r"Suzanne|Empty|Light|Camera|Object|Mesh)(\.\d+)?$"
)
_INVALID_CHARS = re.compile(r"[^A-Za-z0-9_.\-]")
_DUP_SUFFIX = re.compile(r"\.\d{3}$")


@dataclass
class Issue:
    """A single validation finding."""

    severity: str
    obj: str
    category: str
    message: str


# --- Object-level checks (no bmesh needed) ------------------------------------

def check_scale(obj: "Object") -> List[Issue]:
    issues: List[Issue] = []
    if any(component < 0.0 for component in obj.scale):
        issues.append(Issue(ERROR, obj.name, "negative-scale",
                            f"Negative scale {tuple(round(s, 3) for s in obj.scale)}"))
    elif any(abs(component - 1.0) > 1e-4 for component in obj.scale):
        issues.append(Issue(WARNING, obj.name, "unapplied-scale",
                            f"Unapplied scale {tuple(round(s, 3) for s in obj.scale)}"))
    return issues


def check_uvs(obj: "Object") -> List[Issue]:
    issues: List[Issue] = []
    uv_layers = obj.data.uv_layers
    if len(uv_layers) == 0:
        issues.append(Issue(WARNING, obj.name, "missing-uv", "No UV map"))
    elif len(uv_layers) > 1:
        issues.append(Issue(INFO, obj.name, "multiple-uv",
                            f"{len(uv_layers)} UV maps"))
    return issues


def check_materials(obj: "Object") -> List[Issue]:
    if not any(slot.material for slot in obj.material_slots):
        return [Issue(WARNING, obj.name, "no-material", "No material assigned")]
    return []


def check_ngons(obj: "Object") -> List[Issue]:
    ngons = sum(1 for p in obj.data.polygons if p.loop_total > 4)
    if ngons:
        return [Issue(WARNING, obj.name, "ngons", f"{ngons} n-gon(s)")]
    return []


def check_poly_budget(obj: "Object", budget: int) -> List[Issue]:
    tris = sum(max(p.loop_total - 2, 0) for p in obj.data.polygons)
    if tris > budget:
        return [Issue(WARNING, obj.name, "poly-budget",
                      f"{tris:,} triangles exceed budget of {budget:,}")]
    return []


def check_naming(obj: "Object") -> List[Issue]:
    issues: List[Issue] = []
    if _DEFAULT_NAMES.match(obj.name):
        issues.append(Issue(WARNING, obj.name, "default-name",
                            "Uses a default/generic name"))
    if _INVALID_CHARS.search(obj.name):
        issues.append(Issue(WARNING, obj.name, "invalid-name",
                            "Name has spaces or special characters"))
    if _DUP_SUFFIX.search(obj.name):
        issues.append(Issue(INFO, obj.name, "duplicate-name",
                            "Name has a duplicate suffix (.NNN)"))
    return issues


# --- Mesh (bmesh) checks ------------------------------------------------------

def check_non_manifold(obj: "Object", bm: "BMesh") -> List[Issue]:
    count = sum(1 for e in bm.edges if not e.is_manifold and not e.is_wire)
    if count:
        return [Issue(WARNING, obj.name, "non-manifold",
                      f"{count} non-manifold edge(s)")]
    return []


def check_loose(obj: "Object", bm: "BMesh") -> List[Issue]:
    loose_verts = sum(1 for v in bm.verts if not v.link_edges)
    wire_edges = sum(1 for e in bm.edges if not e.link_faces)
    total = loose_verts + wire_edges
    if total:
        return [Issue(WARNING, obj.name, "loose-geometry",
                      f"{loose_verts} loose vert(s), {wire_edges} wire edge(s)")]
    return []


def check_zero_area(obj: "Object", bm: "BMesh") -> List[Issue]:
    count = sum(1 for f in bm.faces if f.calc_area() < 1e-9)
    if count:
        return [Issue(WARNING, obj.name, "zero-area",
                      f"{count} zero-area face(s)")]
    return []


def check_inverted_normals(obj: "Object", bm: "BMesh") -> List[Issue]:
    # Only meaningful for closed, fully-manifold meshes.
    if not bm.faces or any(not e.is_manifold for e in bm.edges):
        return []
    if bm.calc_volume(signed=True) < 0.0:
        return [Issue(ERROR, obj.name, "inverted-normals",
                      "Mesh volume is negative (normals likely inverted)")]
    return []


_BMESH_CHECKS = {
    "non_manifold": check_non_manifold,
    "loose": check_loose,
    "zero_area": check_zero_area,
    "inverted_normals": check_inverted_normals,
}


def validate_objects(objects: Iterable["Object"], settings) -> List[Issue]:
    """Run all enabled checks over ``objects`` and return the collected issues."""
    issues: List[Issue] = []

    bmesh_enabled = [k for k in _BMESH_CHECKS if getattr(settings, f"chk_{k}", False)]

    for obj in objects:
        if getattr(settings, "chk_naming", False):
            issues.extend(check_naming(obj))
        if obj.type != "MESH":
            continue

        if getattr(settings, "chk_scale", False):
            issues.extend(check_scale(obj))
        if getattr(settings, "chk_uvs", False):
            issues.extend(check_uvs(obj))
        if getattr(settings, "chk_materials", False):
            issues.extend(check_materials(obj))
        if getattr(settings, "chk_ngons", False):
            issues.extend(check_ngons(obj))
        if getattr(settings, "chk_poly_budget", False):
            issues.extend(check_poly_budget(obj, settings.poly_budget))

        if bmesh_enabled and obj.data.polygons:
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            try:
                for key in bmesh_enabled:
                    issues.extend(_BMESH_CHECKS[key](obj, bm))
            finally:
                bm.free()

    return issues
