"""The ``spotify`` player backend: Spotify Connect playback through the receiver, controlled over its local API."""

import logging
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Mapping, Optional

from lauschkiste.contract import OperationError
import lauschkiste.common.statefile as statefile
from lauschkiste_plugin_spotify.client import ReceiverClient, ReceiverError

logger = logging.getLogger('lauschkiste.spotify')

POLL_SEC = 1.0
POSITION_SAVE_INTERVAL_SEC = 10.0
FINISHED_MARGIN_MS = 15_000
URI_PREFIX = 'spotify:'
PLAYLIST_PREFIX = 'spotify:playlist:'
QUEUE_WAIT_SEC = 8.0
QUEUE_POLL_SEC = 0.5


def raw_status(receiver: Mapping[str, Any]) -> Dict[str, Any]:
    """Turn the receiver's ``/status`` into the raw (mpd-style) mapping the player module understands."""
    track = receiver.get('track') or {}
    if receiver.get('stopped') or not track:
        return {'state': 'stop', 'playlistlength': 0}
    artists = track.get('artist_names') or []
    return {
        'state': 'pause' if receiver.get('paused') else 'play',
        'file': track.get('uri'),
        'song': 0,
        'playlistlength': 1,
        'elapsed': (track.get('position') or 0) / 1000.0,
        'duration': (track.get('duration') or 0) / 1000.0 or None,
        'title': track.get('name'),
        'artist': ', '.join(artists) if artists else None,
        'album': track.get('album_name'),
        'cover_url': track.get('album_cover_url'),
        'random': receiver.get('shuffle_context') or False,
        'repeat': receiver.get('repeat_context') or False,
    }


def check_uri(uri: Optional[str]) -> str:
    if not uri or not uri.startswith(URI_PREFIX) or uri.count(':') < 2:
        raise ValueError(f"Not a Spotify address (spotify:playlist:...): {uri!r}")
    return uri


class SpotifyBackend:
    """Implements :class:`lauschkiste.player.backend.PlayerBackend` for the parts Spotify can do.

    Content is a ``spotify:`` address (playlist, album, show, track). File queues from the library and folders are
    not available, but the tracks of the active Spotify context are exposed as a jumpable queue."""

    def __init__(self, client: ReceiverClient, poll_sec: float = POLL_SEC,
                 positions_path: Optional[Path] = None):
        self._client = client
        self._poll_sec = poll_sec
        self._positions_path = positions_path
        self._positions = statefile.read_json(positions_path) if positions_path else {}
        self._position_lock = threading.Lock()
        self._position_saved_at = 0.0
        self._saved_position_key: Optional[tuple] = None
        self._last_receiver_status: Dict[str, Any] = {}
        self._callback: Optional[Callable[[Mapping[str, Any]], None]] = None
        self._active = False
        self._status: Dict[str, Any] = {'state': 'stop', 'playlistlength': 0}
        self._volume_steps = 100
        self._shuffle = False
        self._repeat = False
        self._queue_lock = threading.Lock()
        self._queue_uri: Optional[str] = None
        self._queue_entries: List[Dict[str, Any]] = []
        self._cv = threading.Condition()
        self._closed = False
        self._thread = threading.Thread(target=self._poll, name='spotify-status', daemon=True)
        self._thread.start()

    # -- status ---------------------------------------------------------------------------------

    def set_status_callback(self, callback) -> None:
        self._callback = callback

    def set_active(self, active: bool) -> None:
        if not active:
            self._save_position(self._last_receiver_status, force=True)
        with self._cv:
            self._active = active
            self._cv.notify_all()

    def _poll(self) -> None:
        last: Optional[Dict[str, Any]] = None
        while True:
            with self._cv:
                while not self._closed and not self._active:
                    self._cv.wait()
                if self._closed:
                    return
            self.refresh(last_seen=last)
            last = dict(self._status)
            with self._cv:
                if self._closed:
                    return
                self._cv.wait(self._poll_sec)

    def refresh(self, last_seen: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
        """Read the receiver once; the callback gets the status when it changed (or the position moved)."""
        try:
            receiver = self._client.status()
        except ReceiverError:
            receiver = {}
            status = {'state': 'stop', 'playlistlength': 0}
        else:
            self._volume_steps = int(receiver.get('volume_steps') or 100)
            self._shuffle = bool(receiver.get('shuffle_context'))
            self._repeat = bool(receiver.get('repeat_context'))
            status = raw_status(receiver)
            status['volume'] = receiver.get('volume')
            context_uri = receiver.get('context_uri')
            if isinstance(context_uri, str):
                entries = self._load_queue(context_uri)
                if entries:
                    status['playlistlength'] = len(entries)
                    track_uri = (receiver.get('track') or {}).get('uri')
                    for position, entry in enumerate(entries):
                        if entry.get('file') == track_uri:
                            status['song'] = position
                            break
        self._last_receiver_status = receiver
        self._save_position(receiver)
        self._status = status
        if self._callback and self._active and status != last_seen:
            self._callback(status)
        return status

    def playerstatus(self) -> Mapping[str, Any]:
        return dict(self._status)

    def playlistinfo(self) -> List[Dict[str, Any]]:
        context_uri = self._last_receiver_status.get('context_uri')
        if not isinstance(context_uri, str):
            file = self._status.get('file')
            return [{'file': file, 'title': self._status.get('title')}] if file else []
        entries = self._queue_entries if context_uri == self._queue_uri else self._load_queue(context_uri)
        if not entries:
            file = self._status.get('file')
            return [{'file': file, 'title': self._status.get('title')}] if file else []
        return [dict(entry) for entry in entries]

    def _load_queue(self, context_uri: str) -> List[Dict[str, Any]]:
        with self._queue_lock:
            if context_uri == self._queue_uri:
                return list(self._queue_entries)
            listing = self._client.context_tracks(context_uri)
            deadline = time.monotonic() + QUEUE_WAIT_SEC
            while listing and not (listing.get('ready') and listing.get('cached', 0) >= listing.get('length', 0)) \
                    and time.monotonic() < deadline:
                time.sleep(QUEUE_POLL_SEC)
                listing = self._client.context_tracks(context_uri)
            entries = []
            for entry in (listing or {}).get('tracks') or []:
                track = entry.get('track') or {}
                file = entry.get('uri')
                if not isinstance(file, str):
                    continue
                duration = track.get('duration')
                entries.append({
                    'file': file,
                    'title': track.get('name'),
                    'duration': duration / 1000.0 if isinstance(duration, int) and not isinstance(duration, bool)
                    else None,
                })
            self._queue_uri = context_uri
            self._queue_entries = entries
            return list(entries)

    # -- content --------------------------------------------------------------------------------

    def _play(self, uri: Optional[str]) -> None:
        uri = check_uri(uri)
        try:
            receiver = self._client.status()
        except ReceiverError as error:
            raise OperationError(503, 'spotify_unavailable', str(error)) from error
        if not receiver:
            # the receiver accepts a play request without a session and then does nothing
            raise OperationError(409, 'spotify_not_connected',
                                 "The box is not signed in to Spotify yet: open the Spotify app on a phone in the same "
                                 "network and choose the box as the speaker once")
        self._last_receiver_status = receiver
        self._save_position(receiver, force=True)
        with self._position_lock:
            position = self._positions.get(uri) if uri.startswith(PLAYLIST_PREFIX) else None
            position = dict(position) if isinstance(position, dict) else None
        if isinstance(position, dict) and isinstance(position.get('track_uri'), str):
            position_ms = position.get('position_ms')
            if isinstance(position_ms, int) and not isinstance(position_ms, bool) and position_ms >= 0:
                self._client.play(uri, skip_to_uri=position['track_uri'], position=position_ms)
            else:
                self._client.play(uri)
        else:
            self._client.play(uri)
        self.refresh()

    def _save_position(self, receiver: Mapping[str, Any], force: bool = False) -> None:
        context_uri = receiver.get('context_uri')
        track = receiver.get('track')
        if not isinstance(context_uri, str) or not context_uri.startswith(PLAYLIST_PREFIX):
            return
        if not isinstance(track, dict):
            if receiver.get('stopped'):
                with self._position_lock:
                    entry = self._positions.get(context_uri)
                    duration = entry.get('duration_ms') if isinstance(entry, dict) else None
                    position = entry.get('position_ms') if isinstance(entry, dict) else None
                    finished = isinstance(duration, int) and duration > 0 and isinstance(position, int) \
                        and position >= duration - FINISHED_MARGIN_MS
                if finished:
                    self._forget_position(context_uri)
            return
        if not isinstance(track.get('uri'), str):
            return
        position = track.get('position')
        if not isinstance(position, int) or isinstance(position, bool) or position < 0:
            return
        duration = track.get('duration')
        finished = (receiver.get('stopped') and isinstance(duration, int) and not isinstance(duration, bool)
                    and duration > 0
                    and position >= duration - FINISHED_MARGIN_MS)
        if finished:
            self._forget_position(context_uri)
            return
        entry = {'track_uri': track['uri'], 'position_ms': position,
                 'duration_ms': duration if isinstance(duration, int) and not isinstance(duration, bool) else None}
        paused = bool(receiver.get('paused'))
        key = (context_uri, entry['track_uri'], paused, bool(receiver.get('stopped')))
        now = time.monotonic()
        with self._position_lock:
            changed = self._positions.get(context_uri) != entry
            due = now - self._position_saved_at >= POSITION_SAVE_INTERVAL_SEC
            key_changed = key != self._saved_position_key
            if changed:
                self._positions[context_uri] = entry
            if not self._positions_path or not (force or key_changed or due):
                return
            try:
                statefile.write_json(self._positions_path, self._positions)
            except OSError as error:
                logger.error(f"Could not save Spotify playlist positions to '{self._positions_path}': {error}")
                return
            self._position_saved_at = now
            self._saved_position_key = key

    def _forget_position(self, context_uri: str) -> None:
        with self._position_lock:
            entry = self._positions.pop(context_uri, None)
            if entry is None or not self._positions_path:
                return
            try:
                statefile.write_json(self._positions_path, self._positions)
            except OSError as error:
                self._positions[context_uri] = entry
                logger.error(f"Could not save Spotify playlist positions to '{self._positions_path}': {error}")
                return
            self._position_saved_at = time.monotonic()
            self._saved_position_key = None

    def play_single(self, song_url: str) -> None:
        self._play(song_url)

    def play_album(self, albumartist: str, album: str, content_uri: Optional[str] = None) -> None:
        """A playlist, album, show or artist by its address (``content_uri``)."""
        self._play(content_uri)

    def is_second_swipe(self, folder: str) -> bool:
        return False

    # -- transport ------------------------------------------------------------------------------

    def play(self) -> None:
        self._client.resume()

    def stop(self) -> None:
        try:
            self._client.pause()
        except ReceiverError:
            pass

    def pause(self, state: int = 1) -> None:
        self._client.pause() if state else self._client.resume()

    def toggle(self) -> None:
        paused = self._status.get('state') != 'play'
        self._client.resume() if paused else self._client.pause()

    def next(self) -> None:
        self._client.next()

    def prev(self) -> None:
        self._client.prev()

    def seek(self, new_time: float) -> None:
        self._client.seek(int(new_time * 1000))

    def shuffle(self, option: str = 'toggle') -> None:
        self._client.shuffle(not self._shuffle if option == 'toggle' else option in ('1', 'on', 'true'))

    def repeat(self, option: str = 'toggle') -> None:
        self._client.repeat(not self._repeat if option == 'toggle' else option in ('1', 'on', 'true'))

    def jump(self, position: int) -> None:
        context_uri = self._last_receiver_status.get('context_uri')
        if not isinstance(context_uri, str):
            raise NotImplementedError("Spotify has no active context to jump in")
        entries = self._queue_entries if context_uri == self._queue_uri else self._load_queue(context_uri)
        if position < 0 or position >= len(entries):
            raise NotImplementedError(f"Spotify queue position {position} does not exist")
        file = entries[position].get('file')
        if not isinstance(file, str):
            raise NotImplementedError("Spotify queue entry has no track address")
        self._client.play(context_uri, skip_to_uri=file)
        self.refresh()

    def stop_after_current(self, enabled: bool = True) -> None:
        raise NotImplementedError("Spotify cannot stop after the current track")

    def play_folder(self, folder: str, recursive: bool = False) -> None:
        raise NotImplementedError("Spotify does not play folders")

    def play_files(self, paths: List[str], start: int = 0, position: float = 0.0, ordered: bool = False) -> None:
        raise NotImplementedError("Spotify does not play files")

    # -- volume ---------------------------------------------------------------------------------

    def get_volume(self) -> int:
        volume = self._status.get('volume')
        return round(100 * int(volume) / self._volume_steps) if volume is not None else 0

    def set_volume(self, volume: int) -> int:
        volume = max(0, min(100, int(volume)))
        self._client.set_volume(round(volume * self._volume_steps / 100))
        return volume

    def exit(self) -> None:
        self._save_position(self._last_receiver_status, force=True)
        with self._cv:
            self._closed = True
            self._cv.notify_all()
