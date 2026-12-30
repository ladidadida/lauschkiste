"""What a plugin implements to add music from elsewhere to the library."""

from typing import Any, Dict, List, Optional, Protocol


class LibrarySource(Protocol):
    """Further music a player backend or plugin can play (e.g. a music server).

    A source whose songs are URLs uses the name it is registered under as their scheme (``<name>://...``), so that
    the metadata of a playing song is found. Optional: ``search(query)``, songs like those of ``list_songs``."""

    def describe(self) -> Dict[str, Any]:
        """``{'id', 'label', 'views': [{'id', 'label', 'kind': 'items'|'folders', 'content_types'}]}``"""

    def list_items(self, content_types: Optional[List[str]]) -> List[Dict[str, Any]]:
        """Items (albums, playlists, ...) with ``albumartist``, ``album``, ``content_type``, ``content_uri``."""

    def list_songs(self, albumartist: str, album: str, content_uri: Optional[str]) -> List[Dict[str, Any]]: ...

    def get_song(self, song_url: str) -> Optional[Dict[str, Any]]: ...

    def cover(self, song_url: str) -> Optional[str]:
        """URL of the song's cover (absolute or relative to the web app), or None."""

    def refresh(self) -> None: ...
