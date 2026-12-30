"""What the music servers have in common: a cached catalog as library source, resolver and cover proxy."""

import logging
import threading
import time
from collections import OrderedDict
from typing import Any, Dict, List, NamedTuple, Optional, Protocol, Tuple
from urllib.parse import quote, unquote

import requests

from lauschkiste.plugin_api import OperationError

logger = logging.getLogger('lauschkiste.music_servers')

TIMEOUT = (5, 20)
#: After a failed request the server is not asked again for this long (each try would wait for the timeout)
RETRY_AFTER_SEC = 30.0
REMEMBERED_SONGS = 5000


class ServerError(Exception):
    """The server is not reachable, refused the login or answered with an error."""


class Item(NamedTuple):
    """An album or playlist."""
    kind: str
    id: str
    title: str
    artist: Optional[str] = None
    cover: Optional[str] = None


class Track(NamedTuple):
    id: str
    title: Optional[str] = None
    artist: Optional[str] = None
    album: Optional[str] = None
    albumartist: Optional[str] = None
    number: Optional[int] = None
    duration: Optional[float] = None
    cover: Optional[str] = None


class Client(Protocol):
    def items(self) -> List[Item]: ...

    def tracks(self, kind: str, id: str) -> List[Track]:
        """The songs of an album or playlist in order; empty if it is unknown."""

    def track(self, id: str) -> Optional[Track]: ...

    def search(self, query: str) -> List[Track]: ...

    def stream(self, id: str) -> Tuple[str, Dict[str, str]]:
        """URL and headers of the original file."""

    def cover(self, id: str) -> requests.Response: ...


class MusicServerSource:
    """``library.sources`` entry and ``player.resolvers`` scheme ``name``."""

    def __init__(self, name: str, label: str):
        self.name = name
        self.label = label
        self._lock = threading.Lock()
        self._client: Optional[Client] = None
        self._refresh_sec = 600.0
        self._items: Optional[List[Item]] = None
        self._items_at = 0.0
        self._songs: 'OrderedDict[str, Track]' = OrderedDict()
        self._down_until = 0.0
        self.last_error: Optional[str] = None

    # -- the server -----------------------------------------------------------------------------

    def configure(self, client: Optional[Client], refresh_minutes: float) -> None:
        with self._lock:
            self._client = client
            self._refresh_sec = float(refresh_minutes) * 60
            self._items = None
            self._songs.clear()
            self._down_until, self.last_error = 0.0, None

    def status(self) -> Dict[str, Any]:
        """Whether the server is configured and answered the last request."""
        configured = self._client is not None
        return {'configured': configured, 'reachable': configured and self.last_error is None,
                'error': self.last_error}

    def _configured(self) -> Client:
        client = self._client
        if client is None:
            raise OperationError(503, f'{self.name}_not_configured',
                                 f'{self.label}: enter the server address and the login in the settings')
        return client

    def _ask(self, method: str, *args) -> Any:
        client = self._configured()
        if time.monotonic() < self._down_until:
            raise OperationError(503, f'{self.name}_unavailable', self.last_error or 'The server is not reachable')
        try:
            answer = getattr(client, method)(*args)
        except ServerError as error:
            if client is self._client:
                self._down_until = time.monotonic() + RETRY_AFTER_SEC
                self.last_error = str(error)
            raise OperationError(503, f'{self.name}_unavailable', str(error)) from None
        if client is self._client:
            self._down_until, self.last_error = 0.0, None
        return answer

    # -- the catalog ----------------------------------------------------------------------------

    def _catalog(self) -> List[Item]:
        with self._lock:
            known, age = self._items, time.monotonic() - self._items_at
        if known is not None and age < self._refresh_sec:
            return known
        client = self._client
        try:
            items = self._ask('items')
        except OperationError:
            if known is None:
                raise
            return known
        with self._lock:
            if client is self._client:
                self._items, self._items_at = items, time.monotonic()
        return items

    def describe(self) -> Dict[str, Any]:
        return {'id': self.name, 'label': self.label, 'views': [
            {'id': 'albums', 'label': 'Albums', 'kind': 'items', 'content_types': ['album', 'playlist']}]}

    def list_items(self, content_types: Optional[List[str]]) -> List[Dict[str, Any]]:
        if self._client is None:
            return []
        return [{'content_type': item.kind, 'albumartist': item.artist, 'album': item.title,
                 'content_uri': f"{self.name}:{item.kind}:{quote(item.id, safe='')}",
                 'cover_url': self._cover_url(item.cover)}
                for item in self._catalog() if content_types is None or item.kind in content_types]

    def _find(self, albumartist: str, album: str, content_uri: Optional[str]) -> Optional[Tuple[str, str]]:
        if content_uri:
            scheme, _, rest = content_uri.partition(':')
            kind, _, id = rest.partition(':')
            return (kind, unquote(id)) if scheme == self.name and kind in ('album', 'playlist') and id else None
        same_title = [item for item in self._catalog() if item.title == album]
        matching = [item for item in same_title if (item.artist or '') == (albumartist or '')]
        if not matching and len(same_title) == 1:
            matching = same_title
        return (matching[0].kind, matching[0].id) if matching else None

    def list_songs(self, albumartist: str, album: str, content_uri: Optional[str]) -> List[Dict[str, Any]]:
        found = self._find(albumartist, album, content_uri)
        return self._remember(self._ask('tracks', *found)) if found else []

    def search(self, query: str) -> List[Dict[str, Any]]:
        if self._client is None or not query.strip():
            return []
        return self._remember(self._ask('search', query.strip()))

    def get_song(self, song_url: str) -> Optional[Dict[str, Any]]:
        track = self._track(song_url)
        return self._song(track) if track else None

    def cover(self, song_url: str) -> Optional[str]:
        track = self._track(song_url)
        return self._cover_url(track.cover) if track else None

    def refresh(self) -> None:
        with self._lock:
            self._items_at = -self._refresh_sec
            self._songs.clear()
            self._down_until = 0.0

    # -- songs ----------------------------------------------------------------------------------

    def _id(self, song_url: str) -> Optional[str]:
        scheme, _, id = song_url.partition('://')
        return unquote(id) if scheme == self.name and id else None

    def _track(self, song_url: str) -> Optional[Track]:
        id = self._id(song_url)
        if id is None:
            return None
        with self._lock:
            track = self._songs.get(id)
        if track is None:
            track = self._ask('track', id)
            if track is not None:
                self._remember([track])
        return track

    def _remember(self, tracks: List[Track]) -> List[Dict[str, Any]]:
        with self._lock:
            for track in tracks:
                self._songs[track.id] = track
                self._songs.move_to_end(track.id)
            while len(self._songs) > REMEMBERED_SONGS:
                self._songs.popitem(last=False)
        return [self._song(track) for track in tracks]

    def _song(self, track: Track) -> Dict[str, Any]:
        return {'file': f"{self.name}://{quote(track.id, safe='')}", 'title': track.title, 'artist': track.artist,
                'album': track.album, 'albumartist': track.albumartist, 'track': track.number,
                'duration': track.duration, 'cover_url': self._cover_url(track.cover)}

    def resolve(self, url: str) -> Tuple[str, Dict[str, str]]:
        id = self._id(url)
        if id is None:
            raise ValueError(f"No song of {self.label}: '{url}'")
        return self._configured().stream(id)

    # -- covers ---------------------------------------------------------------------------------

    @property
    def cover_route(self) -> str:
        return f'/api/v1/{self.name}/covers'

    def _cover_url(self, cover: Optional[str]) -> Optional[str]:
        return f"{self.cover_route}/{quote(cover, safe='')}" if cover else None

    def load_cover(self, id: str) -> Optional[Tuple[bytes, str]]:
        """The picture and its media type, or None."""
        client = self._client
        if client is None:
            return None
        try:
            with client.cover(id) as response:
                media_type = response.headers.get('content-type', '').split(';')[0].strip().lower()
                if not response.ok or not media_type.startswith('image/') or media_type == 'image/svg+xml':
                    return None
                return response.content, media_type
        except (ServerError, requests.RequestException) as error:
            logger.debug(f"{self.label}: no cover '{id}': {error.__class__.__name__}")
            return None
