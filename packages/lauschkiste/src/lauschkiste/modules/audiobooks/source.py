"""What a plugin implements to add audiobooks from elsewhere."""

from typing import Any, Dict, List, Protocol


class AudiobookSource(Protocol):
    """Audiobooks from somewhere else (e.g. a server), registered at ``audiobooks.sources`` under the
    source id. Their position is kept by the source, not in ``audiobooks.state_file``."""

    def list_books(self) -> List[Dict[str, Any]]:
        """The books as mappings with the fields of :class:`Audiobook` (``source`` is added)."""

    def files(self, book: str) -> List[str]:
        """The track URLs to play, in order; raises :class:`OperationError` if there is no such book."""

    def title(self, book: str) -> str:
        """The title shown while it plays."""

    def position(self, book: str) -> Any:
        """A ``PositionStore`` for the book."""

    def set_finished(self, book: str, finished: bool) -> None:
        """Mark the book finished or not (either way it starts from the beginning next time)."""
