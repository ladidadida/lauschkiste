"""Client of the local control interface of go-librespot (the Spotify Connect receiver the plugin runs)."""

import logging
import urllib.parse
from typing import Any, Dict, Optional

import requests

logger = logging.getLogger('lauschkiste.spotify')

TIMEOUT = (2.0, 5.0)


class ReceiverError(Exception):
    """The receiver did not answer or refused a request."""


class ReceiverClient:
    """HTTP calls to ``http://127.0.0.1:<port>``; every method raises :class:`ReceiverError` on failure."""

    def __init__(self, port: int = 3678, host: str = '127.0.0.1'):
        self.base = f'http://{host}:{port}'
        self._host = host
        self._session = requests.Session()

    def set_port(self, port: int) -> None:
        self.base = f'http://{self._host}:{port}'

    def _call(self, method: str, path: str, body: Optional[Dict[str, Any]] = None) -> Any:
        try:
            response = self._session.request(method, self.base + path, json=body, timeout=TIMEOUT)
        except requests.RequestException as error:
            raise ReceiverError(f"The Spotify receiver does not answer: {error.__class__.__name__}") from error
        if response.status_code == 204 or not response.content:
            return None
        if response.status_code >= 400:
            raise ReceiverError(f"The Spotify receiver answered {response.status_code} to {path}")
        try:
            return response.json()
        except ValueError:
            return None

    def status(self) -> Dict[str, Any]:
        return self._call('GET', '/status') or {}

    def library_playlists(self, offset: int = 0, limit: int = 50) -> Optional[Dict[str, Any]]:
        """A page of the account's playlists; None without a session."""
        return self._call('GET', f'/library/playlists?offset={int(offset)}&limit={int(limit)}')

    def library_albums(self, offset: int = 0, limit: int = 50) -> Optional[Dict[str, Any]]:
        """A page of the account's saved albums; None without a session."""
        return self._call('GET', f'/library/albums?offset={int(offset)}&limit={int(limit)}')

    def context_tracks(self, uri: str) -> Optional[Dict[str, Any]]:
        """The tracks of a playlist, album or show (needs ``metadata.enabled`` in the receiver)."""
        return self._call('GET', '/context/tracks?uri=' + urllib.parse.quote(uri, safe=':'))

    def play(self, uri: str, paused: bool = False, skip_to_uri: Optional[str] = None,
             position: Optional[int] = None) -> None:
        body: Dict[str, Any] = {'uri': uri, 'paused': paused}
        if skip_to_uri is not None:
            body['skip_to_uri'] = skip_to_uri
        if position is not None:
            body['position'] = int(position)
        self._call('POST', '/player/play', body)

    def resume(self) -> None:
        self._call('POST', '/player/resume')

    def pause(self) -> None:
        self._call('POST', '/player/pause')

    def next(self) -> None:
        self._call('POST', '/player/next')

    def prev(self) -> None:
        self._call('POST', '/player/prev')

    def seek(self, milliseconds: int) -> None:
        self._call('POST', '/player/seek', {'position': int(milliseconds)})

    def set_volume(self, steps: int) -> None:
        self._call('POST', '/player/volume', {'volume': int(steps)})

    def shuffle(self, enabled: bool) -> None:
        self._call('POST', '/player/shuffle_context', {'shuffle_context': bool(enabled)})

    def repeat(self, enabled: bool) -> None:
        self._call('POST', '/player/repeat_context', {'repeat_context': bool(enabled)})
