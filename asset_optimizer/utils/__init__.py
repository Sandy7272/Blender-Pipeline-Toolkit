"""Utility layer for the Asset Optimizer add-on.

This package contains pure(ish) logic that is deliberately decoupled from the
operator/UI layer so it can be unit tested headlessly:

* :mod:`logging_setup` - shared logger configuration
* :mod:`mesh_ops`      - bmesh based mesh cleanup primitives
* :mod:`scene_ops`     - object/scene level cleanup
* :mod:`stats`         - analysis, memory estimation and scoring
* :mod:`report`        - CSV/HTML report generation
"""

from . import logging_setup, mesh_ops, report, scene_ops, stats

__all__ = ["logging_setup", "mesh_ops", "scene_ops", "stats", "report"]
