"""The main Optimize operator.

Runs the :class:`OptimizeJob` pipeline. Interactive invocations run modally with
a progress cursor and ESC-to-cancel; ``execute`` (scripts / ``--background``)
runs the whole job synchronously.
"""

from __future__ import annotations

import os
import time
from typing import TYPE_CHECKING

import bpy
from bpy.types import Operator

from ..utils import report as report_utils
from ..utils.logging_setup import get_logger
from .job import OptimizeJob

if TYPE_CHECKING:  # pragma: no cover - typing only
    from ..utils.report import OptimizationReport

_LOG = get_logger()

# How often the modal timer fires (seconds).
_TIMER_INTERVAL = 1.0 / 30.0


class AO_OT_optimize(Operator):
    """Optimize the selected scope: clean meshes, apply transforms and more"""

    bl_idname = "asset_optimizer.optimize"
    bl_label = "Optimize"
    bl_description = "Run the enabled optimization steps over the selected scope"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context) -> bool:
        return context.scene is not None and len(context.scene.objects) > 0

    # -- shared setup --------------------------------------------------------
    def _init_job(self, context) -> bool:
        self._job = OptimizeJob(context, context.scene.asset_optimizer)
        self._start_time = time.perf_counter()
        try:
            self._job.prepare()
        except Exception as exc:  # pragma: no cover - defensive
            _LOG.exception("Optimization failed during preparation")
            self.report({"ERROR"}, f"Preparation failed: {exc}")
            return False
        return True

    def _finish_job(self, context, cancelled: bool) -> "OptimizationReport | None":
        try:
            report = self._job.finalize()
        except Exception as exc:  # pragma: no cover - defensive
            _LOG.exception("Optimization failed during finalize")
            self.report({"ERROR"}, f"Finalize failed: {exc}")
            return None

        report.duration_seconds = time.perf_counter() - self._start_time
        settings = context.scene.asset_optimizer
        if settings.write_report:
            self._write_reports(context, report)

        ops_summary = ", ".join(
            f"{name}: {count}" for name, count in report.operations.items()
        ) or "no changes"
        level = "WARNING" if cancelled else "INFO"
        prefix = "Optimize cancelled" if cancelled else "Optimize complete"
        self.report(
            {level},
            f"{prefix} ({report.duration_seconds:.2f}s) - {ops_summary}",
        )
        _LOG.info("%s: %s", prefix, ops_summary)
        return report

    def _write_reports(self, context, report: "OptimizationReport") -> None:
        settings = context.scene.asset_optimizer
        directory = bpy.path.abspath(settings.report_directory)
        try:
            os.makedirs(directory, exist_ok=True)
        except OSError as exc:
            self.report({"WARNING"}, f"Could not create report folder: {exc}")
            return

        stamp = time.strftime("%Y%m%d_%H%M%S")
        base = os.path.join(directory, f"asset_optimizer_{stamp}")
        try:
            if settings.report_format in {"CSV", "BOTH"}:
                report_utils.write_csv(report, base + ".csv")
            if settings.report_format in {"HTML", "BOTH"}:
                report_utils.write_html(report, base + ".html")
            _LOG.info("Report written to %s", directory)
        except OSError as exc:
            self.report({"WARNING"}, f"Could not write report: {exc}")

    # -- synchronous path ----------------------------------------------------
    def execute(self, context):
        if not self._init_job(context):
            return {"CANCELLED"}
        try:
            self._job.run_to_completion()
        except Exception as exc:  # pragma: no cover - defensive
            _LOG.exception("Optimization failed")
            self.report({"ERROR"}, f"Optimization failed: {exc}")
            return {"CANCELLED"}
        self._finish_job(context, cancelled=False)
        return {"FINISHED"}

    # -- modal path ----------------------------------------------------------
    def invoke(self, context, event):
        if not self._init_job(context):
            return {"CANCELLED"}

        if self._job.total == 0:
            # Nothing to iterate over; finish immediately.
            self._finish_job(context, cancelled=False)
            return {"FINISHED"}

        wm = context.window_manager
        wm.progress_begin(0, 100)
        self._timer = wm.event_timer_add(_TIMER_INTERVAL, window=context.window)
        wm.modal_handler_add(self)
        context.workspace.status_text_set("Optimizing... (ESC to cancel)")
        return {"RUNNING_MODAL"}

    def modal(self, context, event):
        if event.type in {"ESC", "RIGHTMOUSE"}:
            self._cleanup_modal(context)
            self._finish_job(context, cancelled=True)
            return {"CANCELLED"}

        if event.type != "TIMER":
            return {"PASS_THROUGH"}

        try:
            done = self._job.step_batch()
        except Exception as exc:  # pragma: no cover - defensive
            _LOG.exception("Optimization failed during modal step")
            self._cleanup_modal(context)
            self.report({"ERROR"}, f"Optimization failed: {exc}")
            return {"CANCELLED"}

        context.window_manager.progress_update(int(self._job.progress * 100))
        context.workspace.status_text_set(
            f"Optimizing... {self._job.processed}/{self._job.total} (ESC to cancel)"
        )

        if done:
            self._cleanup_modal(context)
            self._finish_job(context, cancelled=False)
            return {"FINISHED"}
        return {"RUNNING_MODAL"}

    def _cleanup_modal(self, context) -> None:
        wm = context.window_manager
        if getattr(self, "_timer", None) is not None:
            wm.event_timer_remove(self._timer)
            self._timer = None
        wm.progress_end()
        context.workspace.status_text_set(None)
