"""The optimization job pipeline.

``OptimizeJob`` encapsulates all the work of an optimization run and exposes it
as discrete steps so that both the synchronous ``execute`` path (used in
``--background`` and from scripts) and the non-blocking modal path (interactive
UI) can share exactly the same logic.

Lifecycle::

    job = OptimizeJob(context, settings)
    job.prepare()                 # deletions + before-stats (fast)
    while not job.step_batch():    # per-object mesh work (the heavy part)
        ...                        # yield to the UI between batches
    job.finalize()                # material merge + after-stats + scoring
"""

from __future__ import annotations

import time
from collections import OrderedDict
from typing import TYPE_CHECKING, List

import bpy

from ..utils import mesh_ops, scene_ops
from ..utils.logging_setup import get_logger
from ..utils.report import OptimizationReport
from ..utils.stats import compute_score, gather_stats

if TYPE_CHECKING:  # pragma: no cover - typing only
    from bpy.types import Context, Object

_LOG = get_logger()


class OptimizeJob:
    """Stateful, resumable optimization job."""

    def __init__(self, context: "Context", settings) -> None:
        self._context = context
        self._settings = settings
        self._objects: List["Object"] = []
        self._index = 0
        self.counters: "OrderedDict[str, int]" = OrderedDict()
        self.report_data: "OptimizationReport | None" = None
        self._before_stats = None

    # -- scope ---------------------------------------------------------------
    def _scope_objects(self) -> List["Object"]:
        if self._settings.scope == "SELECTED":
            return [o for o in self._context.selected_objects if o.name in bpy.data.objects]
        return list(self._context.scene.objects)

    # -- counters ------------------------------------------------------------
    def _bump(self, name: str, amount: int = 1) -> None:
        if amount:
            self.counters[name] = self.counters.get(name, 0) + amount

    # -- lifecycle -----------------------------------------------------------
    def prepare(self) -> None:
        """Gather before-stats and perform fast, whole-scope deletions."""
        settings = self._settings
        scope = self._scope_objects()
        self._before_stats = gather_stats(scope)

        if settings.delete_hidden:
            self._bump("Hidden meshes deleted", scene_ops.delete_hidden_meshes(scope))
        if settings.delete_cameras:
            self._bump("Cameras deleted", scene_ops.delete_objects_of_type(scope, "CAMERA"))
        if settings.delete_lights:
            self._bump("Lights deleted", scene_ops.delete_objects_of_type(scope, "LIGHT"))
        if settings.delete_empties:
            self._bump("Empties deleted", scene_ops.delete_empties(scope))

        # Rebuild the working list from what survived the deletions.
        self._objects = scene_ops.iter_mesh_objects(self._scope_objects())
        self._index = 0
        _LOG.info("Prepared job: %d mesh object(s) to process", len(self._objects))

    @property
    def total(self) -> int:
        return len(self._objects)

    @property
    def processed(self) -> int:
        return self._index

    @property
    def progress(self) -> float:
        if not self._objects:
            return 1.0
        return self._index / len(self._objects)

    def _needs_mesh_pass(self) -> bool:
        s = self._settings
        return any(
            (
                s.merge_by_distance,
                s.delete_loose,
                s.dissolve_degenerate,
                s.recalc_normals,
                s.triangulate,
            )
        )

    def _process_object(self, obj: "Object") -> None:
        s = self._settings
        ctx = self._context

        if s.apply_modifiers:
            self._bump("Modifiers applied", scene_ops.apply_modifiers(ctx, obj))

        if s.apply_location or s.apply_rotation or s.apply_scale:
            if scene_ops.apply_transforms(
                ctx, obj, s.apply_location, s.apply_rotation, s.apply_scale
            ):
                self._bump("Transforms applied")

        if not self._needs_mesh_pass():
            return

        bm = mesh_ops.read_bmesh(obj)
        try:
            if s.merge_by_distance:
                self._bump(
                    "Vertices merged",
                    mesh_ops.merge_by_distance(bm, s.merge_threshold),
                )
            if s.delete_loose:
                self._bump("Loose elements removed", mesh_ops.delete_loose(bm))
            if s.dissolve_degenerate:
                mesh_ops.dissolve_degenerate(bm, s.degenerate_threshold)
            if s.recalc_normals:
                mesh_ops.recalculate_normals(bm)
            if s.triangulate:
                self._bump("Faces triangulated", mesh_ops.triangulate(bm))
            mesh_ops.write_bmesh(obj, bm)
        except Exception:  # pragma: no cover - defensive; never leak a bmesh
            bm.free()
            raise

    def step_batch(self, time_budget: float = 0.05) -> bool:
        """Process objects until ``time_budget`` seconds elapse or work is done.

        Returns ``True`` when every object has been processed.
        """
        start = time.perf_counter()
        while self._index < len(self._objects):
            obj = self._objects[self._index]
            self._index += 1
            if obj.name in bpy.data.objects:
                self._process_object(obj)
            if time.perf_counter() - start >= time_budget:
                break
        return self._index >= len(self._objects)

    def run_to_completion(self) -> None:
        """Synchronously process every object (used in background/scripts)."""
        while not self.step_batch(time_budget=float("inf")):
            pass

    def finalize(self) -> "OptimizationReport":
        """Run whole-scope finishing work and build the report."""
        settings = self._settings

        if settings.merge_duplicate_materials:
            self._bump(
                "Duplicate materials merged",
                scene_ops.merge_duplicate_materials(),
            )

        after_stats = gather_stats(self._scope_objects())
        score_before, grade_before, _ = compute_score(
            self._before_stats, settings.target
        )
        score_after, grade_after, _ = compute_score(after_stats, settings.target)

        self.report_data = OptimizationReport(
            target=settings.target,
            before=self._before_stats,
            after=after_stats,
            operations=dict(self.counters),
            blender_version=bpy.app.version_string,
            score_before=score_before,
            score_after=score_after,
            grade_before=grade_before,
            grade_after=grade_after,
        )

        settings.last_score = score_after
        settings.last_grade = grade_after
        settings.last_summary = (
            f"{after_stats.triangle_count:,} tris "
            f"(was {self._before_stats.triangle_count:,})"
        )
        return self.report_data
