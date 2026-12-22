"""The Spotify library source: the account's playlists and saved albums in Library, Music."""

import threading
import time
from typing import Any, Dict, List, Optional

from lauschkiste_plugin_spotify.client import ReceiverClient

CACHE_SEC = 60.0
PAGE = 50
MAX_ITEMS = 500
TRACKS_WAIT_SEC = 8.0
TRACKS_POLL_SEC = 0.5
#: Shown instead of the list while nobody has signed in (playing it explains what to do)
CONNECT_URI = 'spotify:connect:lauschkiste'


class SpotifySource:
    """Implements :class:`lauschkiste.content.library.module.LibrarySource`.

    The lists come from the receiver's local interface, i.e. with the account the phone signed in with; nothing
    is asked of the Spotify web API. A playlist or album is one item (``content_uri`` is its Spotify address)."""

    def __init__(self, client: ReceiverClient, box_name: str = 'Lauschkiste'):
        self._client = client
        self.box_name = box_name
        self._lock = threading.Lock()
        self._items: Optional[List[Dict[str, Any]]] = None
        self._loaded = 0.0
        self._covers: Dict[str, str] = {}

    def describe(self) -> Dict[str, Any]:
        return {'id': 'spotify', 'label': 'Spotify',
                'views': [{'id': 'albums', 'label': 'Spotify', 'kind': 'items',
                           'content_types': ['playlist', 'album']}]}

    # -- items ----------------------------------------------------------------------------------

    def _pages(self, fetch) -> Optional[List[Dict[str, Any]]]:
        """All entries of a paged listing (at most MAX_ITEMS); None without a session."""
        entries: List[Dict[str, Any]] = []
        while len(entries) < MAX_ITEMS:
            page = fetch(len(entries), PAGE)
            if page is None:
                return None
            batch = page.get('items') or []
            entries.extend(batch)
            if not batch or len(entries) >= int(page.get('total') or 0):
                break
        return entries

    def _load(self) -> List[Dict[str, Any]]:
        playlists = self._pages(self._client.library_playlists)
        if playlists is None:
            return [{'albumartist': f"Choose '{self.box_name}' as the speaker in the Spotify app, once",
                     'album': 'Connect Spotify', 'content_type': 'playlist', 'content_uri': CONNECT_URI}]
        albums = self._pages(self._client.library_albums) or []
        items = [{'albumartist': _owner(entry.get('owner_username')), 'album': entry.get('name') or '',
                  'content_type': 'playlist', 'content_uri': entry.get('uri'), 'cover_url': entry.get('image_url')}
                 for entry in playlists if entry.get('uri')]
        items += [{'albumartist': ', '.join(entry.get('artist_names') or []), 'album': entry.get('name') or '',
                   'content_type': 'album', 'content_uri': entry.get('uri'), 'cover_url': entry.get('image_url')}
                  for entry in albums if entry.get('uri')]
        return items

    def list_items(self, content_types: Optional[List[str]]) -> List[Dict[str, Any]]:
        with self._lock:
            if self._items is None or time.monotonic() - self._loaded > CACHE_SEC:
                self._items = self._load()
                self._loaded = time.monotonic()
            items = list(self._items)
        for item in items:
            if item.get('cover_url') and item.get('content_uri'):
                self._covers[item['content_uri']] = item['cover_url']
        return [item for item in items if not content_types or item['content_type'] in content_types
                or item['content_uri'] == CONNECT_URI]

    # -- songs ----------------------------------------------------------------------------------

    def list_songs(self, albumartist: str, album: str, content_uri: Optional[str]) -> List[Dict[str, Any]]:
        if not content_uri or content_uri == CONNECT_URI:
            return []
        deadline = time.monotonic() + TRACKS_WAIT_SEC
        listing = self._client.context_tracks(content_uri)
        # the receiver enumerates a playlist in the background: ready=false (and no tracks) at first
        while listing and not (listing.get('ready') and listing.get('cached', 0) >= listing.get('length', 0)) \
                and time.monotonic() < deadline:
            time.sleep(TRACKS_POLL_SEC)
            listing = self._client.context_tracks(content_uri)
        songs = []
        for number, entry in enumerate((listing or {}).get('tracks') or [], 1):
            track = entry.get('track') or {}
            cover = track.get('album_cover_url')
            if cover:
                self._covers[entry['uri']] = cover
            songs.append({'file': entry['uri'], 'title': track.get('name') or entry['uri'],
                          'artist': ', '.join(track.get('artist_names') or []), 'album': track.get('album_name'),
                          'albumartist': albumartist, 'track': str(number),
                          'duration': (track.get('duration') or 0) / 1000.0 or None, 'cover_url': cover})
        return songs

    def get_song(self, song_url: str) -> Optional[Dict[str, Any]]:
        return None

    def cover(self, song_url: str) -> Optional[str]:
        return self._covers.get(song_url)

    def refresh(self) -> None:
        with self._lock:
            self._items = None


def _owner(name: Optional[str]) -> str:
    return 'Spotify' if not name or name == 'spotify' else name
