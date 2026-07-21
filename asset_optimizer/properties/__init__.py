"""Property definitions for the Asset Optimizer add-on."""

from . import settings


def register() -> None:
    settings.register()


def unregister() -> None:
    settings.unregister()
