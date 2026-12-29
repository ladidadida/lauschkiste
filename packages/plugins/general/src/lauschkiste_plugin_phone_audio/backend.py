"""The player backend ``phone``: what the connected phone plays, and its transport over AVRCP."""

import threading
from typing import Any, Callable, Dict, List, Mapping, Optional

BACKEND = 'phone'


class PhoneBackend:
    """Shows and controls the phone; it has no content of its own and never plays files."""

    def __init__(self, command: Callable[[str], None], wake: Callable[[], None]):
        """``command(name)`` sends Play, Pause, Next or Previous to the phone, ``wake()`` has the plugin look again."""
        self._command = command
        self._wake = wake
        self._callback: Callable[[Mapping[str, Any]], None] = lambda status: None
        self._lock = threading.Lock()
        self._status: Dict[str, Any] = {'state': 'stop'}
        self.active = False
        #: The box stopped the phone; until it is silent it counts as stopped
        self.stopping = False

    # -- the plugin's side ----------------------------------------------------------------------

    def update(self, status: Dict[str, Any]) -> None:
        with self._lock:
            changed = status != self._status
            self._status = status
        if changed and self.active:
            self._callback(status)

    # -- the player's side ----------------------------------------------------------------------

    def set_status_callback(self, callback: Callable[[Mapping[str, Any]], None]) -> None:
        self._callback = callback

    def set_active(self, active: bool) -> None:
        self.active = active
        if active:
            self._callback(self.playerstatus())

    def _playing(self) -> bool:
        return self.playerstatus()['state'] == 'play'

    def play(self) -> None:
        self.stopping = False
        self._command('Play')

    def stop(self) -> None:
        if self._playing():
            self.stopping = True
            self._command('Pause')
            self._wake()

    def pause(self, state: int = 1) -> None:
        if not state:
            self.play()
        elif self._playing():
            self._command('Pause')

    def toggle(self) -> None:
        self.pause(1 if self._playing() else 0)

    def next(self) -> None:
        self._command('Next')

    def prev(self) -> None:
        self._command('Previous')

    def playerstatus(self) -> Dict[str, Any]:
        with self._lock:
            return dict(self._status)

    def playlistinfo(self) -> List[Dict[str, Any]]:
        return []

    def get_volume(self) -> int:
        return 100

    def exit(self) -> None:
        return None

    def _not_supported(self, *_args: Any, **_kwargs: Any) -> Any:
        raise NotImplementedError('The phone does not offer this')

    seek = shuffle = repeat = jump = stop_after_current = set_volume = _not_supported
    play_single = play_folder = play_files = _not_supported

    def is_second_swipe(self, folder: str) -> bool:
        return False


def raw_status(state: str, name: str, track: Mapping[str, Any], elapsed: Optional[float]) -> Dict[str, Any]:
    """The backend status from the AVRCP properties of a phone."""
    duration = track.get('Duration')
    seconds = duration / 1000 if isinstance(duration, int) and 0 < duration < 0xFFFFFFFF else None
    if elapsed is not None and seconds is not None:
        elapsed = min(elapsed, seconds)
    return {'state': state, 'name': name, 'title': track.get('Title') or None, 'artist': track.get('Artist') or None,
            'album': track.get('Album') or None, 'duration': seconds, 'elapsed': round(elapsed or 0.0)}
