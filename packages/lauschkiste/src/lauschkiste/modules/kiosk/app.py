"""What a plugin implements to bring its own kiosk app."""

from pathlib import Path
from typing import Protocol


class KioskApp(Protocol):
    """A frontend for the screen on the box, registered at ``kiosk.apps``."""

    def directory(self) -> Path:
        """The folder with the app's built web files."""
