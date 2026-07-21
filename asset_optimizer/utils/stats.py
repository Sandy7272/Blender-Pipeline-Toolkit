"""Scene analysis, memory estimation and optimization scoring.

The statistics gathered here are intentionally cheap to compute (they read
mesh loop/vertex counts directly rather than building a ``bmesh``) so that the
Analyze operator stays responsive even on large scenes.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Dict, Iterable, List, Tuple

from .scene_ops import has_unapplied_scale

if TYPE_CHECKING:  # pragma: no cover - typing only
    from bpy.types import Object


# Per-target polygon budgets and unit expectations. These drive the scoring
# thresholds and the LOD/optimization suggestions. Budgets are deliberately
# conservative "per asset" figures typical of real-time pipelines.
TARGET_PRESETS: Dict[str, Dict[str, object]] = {
    "GENERIC": {"label": "Generic", "poly_budget": 150_000},
    "UNREAL": {"label": "Unreal Engine 5", "poly_budget": 120_000},
    "UNITY": {"label": "Unity", "poly_budget": 80_000},
    "GODOT": {"label": "Godot", "poly_budget": 60_000},
    "THREEJS": {"label": "Three.js", "poly_budget": 50_000},
    "WEBGL": {"label": "WebGL / Mobile", "poly_budget": 30_000},
}

DEFAULT_TARGET = "GENERIC"


@dataclass
class SceneStats:
    """Aggregated statistics for a set of objects."""

    object_count: int = 0
    mesh_count: int = 0
    vertex_count: int = 0
    triangle_count: int = 0
    face_count: int = 0
    ngon_count: int = 0
    material_count: int = 0
    duplicate_material_count: int = 0
    unapplied_scale_count: int = 0
    modifier_count: int = 0
    estimated_bytes: int = 0
    per_object_triangles: Dict[str, int] = field(default_factory=dict)


def estimate_memory(vertex_count: int, triangle_count: int) -> int:
    """Return a rough GPU memory estimate in bytes.

    Assumes an interleaved vertex of position + normal + UV (32 bytes) and a
    32-bit index per triangle corner. This is an *estimate* for guidance, not an
    exact figure.
    """
    vertex_bytes = vertex_count * 32
    index_bytes = triangle_count * 3 * 4
    return vertex_bytes + index_bytes


def human_bytes(num_bytes: int) -> str:
    """Format a byte count as a human readable string."""
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024.0 or unit == "GB":
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} GB"


def _count_duplicate_materials(materials: Iterable) -> int:
    import re

    suffix = re.compile(r"^(.*)\.\d{3}$")
    names = {mat.name for mat in materials}
    duplicates = 0
    for name in names:
        match = suffix.match(name)
        if match and match.group(1) in names:
            duplicates += 1
    return duplicates


def gather_stats(objects: Iterable["Object"]) -> SceneStats:
    """Collect statistics across the provided objects."""
    stats = SceneStats()
    seen_materials = set()

    object_list = list(objects)
    stats.object_count = len(object_list)

    for obj in object_list:
        stats.modifier_count += len(obj.modifiers)

        if obj.type != "MESH":
            continue

        stats.mesh_count += 1
        mesh = obj.data
        stats.vertex_count += len(mesh.vertices)

        obj_triangles = 0
        for polygon in mesh.polygons:
            corners = polygon.loop_total
            stats.face_count += 1
            if corners >= 3:
                obj_triangles += corners - 2
            if corners > 4:
                stats.ngon_count += 1
        stats.triangle_count += obj_triangles
        stats.per_object_triangles[obj.name] = obj_triangles

        if has_unapplied_scale(obj):
            stats.unapplied_scale_count += 1

        for slot in obj.material_slots:
            if slot.material is not None:
                seen_materials.add(slot.material)

    stats.material_count = len(seen_materials)
    stats.duplicate_material_count = _count_duplicate_materials(seen_materials)
    stats.estimated_bytes = estimate_memory(
        stats.vertex_count, stats.triangle_count
    )
    return stats


def _grade_from_score(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= 60:
        return "C"
    if score >= 40:
        return "D"
    return "F"


def compute_score(
    stats: SceneStats, target: str = DEFAULT_TARGET
) -> Tuple[int, str, List[str]]:
    """Compute an optimization score (0-100), a letter grade and suggestions.

    The score starts at 100 and deducts penalties for exceeding the target
    polygon budget, for n-gons, unapplied scale and duplicate materials.
    """
    preset = TARGET_PRESETS.get(target, TARGET_PRESETS[DEFAULT_TARGET])
    budget = int(preset["poly_budget"])
    score = 100.0
    suggestions: List[str] = []

    # Polygon budget: up to -40 as the mesh grows past the budget.
    if stats.triangle_count > budget:
        overage = (stats.triangle_count - budget) / budget
        penalty = min(overage * 40.0, 40.0)
        score -= penalty
        suggestions.append(
            f"Triangle count ({stats.triangle_count:,}) exceeds the "
            f"{preset['label']} budget ({budget:,}). Consider decimation or LODs."
        )

    # N-gons: up to -20 based on their share of faces.
    if stats.ngon_count > 0 and stats.face_count > 0:
        ratio = stats.ngon_count / stats.face_count
        score -= min(ratio * 100.0, 20.0)
        suggestions.append(
            f"{stats.ngon_count:,} n-gon(s) found. Triangulate for reliable "
            "real-time shading and export."
        )

    # Unapplied scale: up to -20.
    if stats.unapplied_scale_count > 0 and stats.mesh_count > 0:
        ratio = stats.unapplied_scale_count / stats.mesh_count
        score -= min(ratio * 20.0, 20.0)
        suggestions.append(
            f"{stats.unapplied_scale_count} object(s) have unapplied scale. "
            "Apply scale to avoid lighting and physics artifacts."
        )

    # Duplicate materials: up to -20.
    if stats.duplicate_material_count > 0:
        score -= min(stats.duplicate_material_count * 5.0, 20.0)
        suggestions.append(
            f"{stats.duplicate_material_count} duplicate material(s) detected "
            "(e.g. 'Metal.001'). Merge to reduce draw calls."
        )

    if not suggestions:
        suggestions.append("No major issues detected for the selected target.")

    final = int(max(0.0, min(100.0, round(score))))
    return final, _grade_from_score(final), suggestions
