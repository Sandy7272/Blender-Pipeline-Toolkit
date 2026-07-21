"""Import and Export batch operators (modal + background paths)."""

from __future__ import annotations

import time

from bpy.types import Operator

from ..utils.logging_setup import get_logger
from .job import BatchJob

_LOG = get_logger()
_TIMER_INTERVAL = 1.0 / 30.0


class _BatchModalMixin:
    """Shared modal/background driving logic. Subclasses set ``MODE``."""

    MODE = "IMPORT"

    def _start(self, context) -> bool:
        self._job = BatchJob(context, self._get_settings(context), self.MODE)
        self._t0 = time.perf_counter()
        self._job.prepare()
        return self._job.total > 0

    def _get_settings(self, context):
        return context.scene.batch_io_manager

    def _finish(self, context, cancelled: bool):
        report = self._job.finalize()
        report.duration_seconds = time.perf_counter() - self._t0
        verb = self.MODE.capitalize()
        level = "WARNING" if cancelled or report.failed else "INFO"
        self.report(
            {level},
            f"{verb}: {report.succeeded} ok, {report.failed} failed, "
            f"{report.total_objects} object(s) in {report.duration_seconds:.2f}s"
            + (" (cancelled)" if cancelled else ""),
        )

    # -- background ----------------------------------------------------------
    def execute(self, context):
        if not self._start(context):
            self.report({"WARNING"}, f"Nothing to {self.MODE.lower()}.")
            return {"CANCELLED"}
        try:
            self._job.run_to_completion()
        except Exception as exc:  # pragma: no cover - defensive
            _LOG.exception("Batch %s failed", self.MODE)
            self.report({"ERROR"}, f"{self.MODE} failed: {exc}")
            return {"CANCELLED"}
        self._finish(context, cancelled=False)
        return {"FINISHED"}

    # -- modal ---------------------------------------------------------------
    def invoke(self, context, event):
        if not self._start(context):
            self.report({"WARNING"}, f"Nothing to {self.MODE.lower()}.")
            return {"CANCELLED"}
        wm = context.window_manager
        wm.progress_begin(0, 100)
        self._timer = wm.event_timer_add(_TIMER_INTERVAL, window=context.window)
        wm.modal_handler_add(self)
        context.workspace.status_text_set(f"{self.MODE.title()}... (ESC to cancel)")
        return {"RUNNING_MODAL"}

    def modal(self, context, event):
        if event.type in {"ESC"}:
            self._cleanup(context)
            self._finish(context, cancelled=True)
            return {"CANCELLED"}
        if event.type != "TIMER":
            return {"PASS_THROUGH"}
        try:
            done = self._job.step_batch()
        except Exception as exc:  # pragma: no cover - defensive
            _LOG.exception("Batch %s failed", self.MODE)
            self._cleanup(context)
            self.report({"ERROR"}, f"{self.MODE} failed: {exc}")
            return {"CANCELLED"}
        context.window_manager.progress_update(int(self._job.progress * 100))
        context.workspace.status_text_set(
            f"{self.MODE.title()}... {self._job.processed}/{self._job.total} (ESC to cancel)"
        )
        if done:
            self._cleanup(context)
            self._finish(context, cancelled=False)
            return {"FINISHED"}
        return {"RUNNING_MODAL"}

    def _cleanup(self, context) -> None:
        wm = context.window_manager
        if getattr(self, "_timer", None) is not None:
            wm.event_timer_remove(self._timer)
            self._timer = None
        wm.progress_end()
        context.workspace.status_text_set(None)


class BIO_OT_import(_BatchModalMixin, Operator):
    """Batch import every matching file from the import folder"""

    bl_idname = "batch_io_manager.import_batch"
    bl_label = "Import Folder"
    bl_options = {"REGISTER", "UNDO"}
    MODE = "IMPORT"


class BIO_OT_export(_BatchModalMixin, Operator):
    """Batch export objects to the export folder"""

    bl_idname = "batch_io_manager.export_batch"
    bl_label = "Export"
    bl_options = {"REGISTER"}
    MODE = "EXPORT"

    @classmethod
    def poll(cls, context) -> bool:
        return context.scene is not None and len(context.scene.objects) > 0
