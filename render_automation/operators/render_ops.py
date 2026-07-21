"""The Render operator (modal progress + background execute)."""

from __future__ import annotations

import time

from bpy.types import Operator

from ..utils.logging_setup import get_logger
from .job import RenderJob

_LOG = get_logger()
_TIMER_INTERVAL = 0.05


class RA_OT_render(Operator):
    """Render the configured shots (angles, turntable, or active camera)"""

    bl_idname = "render_automation.render"
    bl_label = "Render"
    bl_description = "Render all configured shots to the output folder"
    bl_options = {"REGISTER"}

    @classmethod
    def poll(cls, context) -> bool:
        return context.scene is not None and len(context.scene.objects) > 0

    def _start(self, context) -> bool:
        self._job = RenderJob(context, context.scene.render_automation)
        self._t0 = time.perf_counter()
        self._job.prepare()
        return self._job.total > 0

    def _finish(self, context, cancelled: bool):
        self._job.finalize()
        elapsed = time.perf_counter() - self._t0
        count = len(self._job.rendered)
        level = "WARNING" if cancelled else "INFO"
        self.report(
            {level},
            f"Rendered {count} image(s) in {elapsed:.1f}s"
            + (" (cancelled)" if cancelled else ""),
        )

    def execute(self, context):
        if not self._start(context):
            self.report({"WARNING"}, "No shots configured to render.")
            return {"CANCELLED"}
        try:
            done = False
            while not done:
                done = self._job.step()
        except Exception as exc:  # pragma: no cover - defensive
            _LOG.exception("Render failed")
            self._job.finalize()
            self.report({"ERROR"}, f"Render failed: {exc}")
            return {"CANCELLED"}
        self._finish(context, cancelled=False)
        return {"FINISHED"}

    def invoke(self, context, event):
        if not self._start(context):
            self.report({"WARNING"}, "No shots configured to render.")
            return {"CANCELLED"}
        wm = context.window_manager
        wm.progress_begin(0, 100)
        self._timer = wm.event_timer_add(_TIMER_INTERVAL, window=context.window)
        wm.modal_handler_add(self)
        context.workspace.status_text_set("Rendering... (ESC to cancel)")
        return {"RUNNING_MODAL"}

    def modal(self, context, event):
        if event.type == "ESC":
            self._cleanup(context)
            self._finish(context, cancelled=True)
            return {"CANCELLED"}
        if event.type != "TIMER":
            return {"PASS_THROUGH"}
        try:
            done = self._job.step()
        except Exception as exc:  # pragma: no cover - defensive
            _LOG.exception("Render failed")
            self._cleanup(context)
            self._job.finalize()
            self.report({"ERROR"}, f"Render failed: {exc}")
            return {"CANCELLED"}
        context.window_manager.progress_update(int(self._job.progress * 100))
        context.workspace.status_text_set(
            f"Rendering... {self._job.processed}/{self._job.total} (ESC to cancel)"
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
