"""Render job pipeline: builds a shot list and renders it frame by frame."""

from __future__ import annotations

import os
from typing import TYPE_CHECKING, List, Optional, Tuple

import bpy

from ..utils import camera as camera_utils
from ..utils import render as render_utils
from ..utils.logging_setup import get_logger

if TYPE_CHECKING:  # pragma: no cover - typing only
    from bpy.types import Context, Object

_LOG = get_logger()

_ORDERED_VIEWS = ("front", "back", "right", "left", "top", "bottom", "perspective")


class RenderJob:
    """Resumable multi-shot render job."""

    def __init__(self, context: "Context", settings) -> None:
        self._context = context
        self._settings = settings
        self._shots: List[Tuple[str, Optional[Tuple[float, float, float]]]] = []
        self._index = 0
        self._temp_camera: Optional["Object"] = None
        self._snapshot = None
        self.rendered: List[str] = []

    def _scope_objects(self):
        if self._settings.scope == "SELECTED" and self._context.selected_objects:
            return list(self._context.selected_objects)
        return list(self._context.scene.objects)

    def prepare(self) -> None:
        scene = self._context.scene
        settings = self._settings

        self._snapshot = render_utils.snapshot(scene)
        render_utils.apply_settings(scene, settings)

        self._folder = bpy.path.abspath(settings.output_folder)
        os.makedirs(self._folder, exist_ok=True)
        self._ext = render_utils.FORMAT_EXTENSION[settings.file_format]
        self._base = settings.base_name or (scene.name or "render")

        center, size = camera_utils.compute_bounds(self._scope_objects())
        self._center, self._size = center, size

        # Choose or create a camera.
        if settings.mode == "CAMERA" and scene.camera is not None:
            self._camera = scene.camera
        else:
            self._camera = camera_utils.create_camera()
            self._temp_camera = self._camera
            scene.camera = self._camera

        # Build the shot list.
        if settings.mode == "TURNTABLE":
            self._shots = camera_utils.build_turntable_shots(settings.turntable_frames)
        elif settings.mode == "ANGLES":
            enabled = [v for v in _ORDERED_VIEWS if getattr(settings, f"view_{v}", False)]
            self._shots = camera_utils.build_angle_shots(enabled)
        else:  # CAMERA
            self._shots = [(self._base, None)]

        self._index = 0
        _LOG.info("Prepared render job with %d shot(s)", len(self._shots))

    @property
    def total(self) -> int:
        return len(self._shots)

    @property
    def processed(self) -> int:
        return self._index

    @property
    def progress(self) -> float:
        return 1.0 if not self._shots else self._index / len(self._shots)

    def step(self) -> bool:
        """Render the next shot. Returns ``True`` when finished."""
        if self._index >= len(self._shots):
            return True
        label, direction = self._shots[self._index]
        self._index += 1

        if direction is not None:
            camera_utils.aim_camera(self._camera, self._center, self._size, direction)

        if self._settings.mode == "CAMERA":
            filepath = os.path.join(self._folder, self._base)
        else:
            filepath = os.path.join(self._folder, f"{self._base}_{label}")

        render_utils.render_still(self._context.scene, filepath)
        self.rendered.append(filepath + self._ext)
        _LOG.info("Rendered %s", os.path.basename(filepath) + self._ext)
        return self._index >= len(self._shots)

    def finalize(self) -> None:
        if self._temp_camera is not None:
            cam_data = self._temp_camera.data
            bpy.data.objects.remove(self._temp_camera, do_unlink=True)
            if cam_data.users == 0:
                bpy.data.cameras.remove(cam_data)
            self._temp_camera = None
        if self._snapshot is not None:
            render_utils.restore(self._context.scene, self._snapshot)
