"""The jingle core module: startup and shutdown sounds, and playing a sound on demand."""

import logging
import signal
import threading
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field

import lauschkiste.common.paths
from lauschkiste.player.audio_output import play_file
from lauschkiste.contract import CoreModule, OperationError, action

logger = logging.getLogger('lauschkiste.player.jingle')

SHUTDOWN_SOUND_TIMEOUT = 3.0
DEFAULT_SOUNDS = {'startup_sound': 'startupsound.wav', 'shutdown_sound': 'shutdownsound.wav'}


def sound_path(value: str, key: str = 'startup_sound') -> Path:
    """``default``: the packaged sound; anything else: a path (relative ones below the home)."""
    if value == 'default':
        return lauschkiste.common.paths.resource('audio', DEFAULT_SOUNDS[key])
    return lauschkiste.common.paths.resolve(value)


class JingleSettings(BaseModel):
    startup_sound: str = Field('default', title='Startup sound',
                               description="'default', a file in the home, or empty for none")
    shutdown_sound: str = Field('default', title='Shutdown sound',
                                description="'default', a file in the home, or empty for none")
    volume: Optional[int] = Field(None, ge=0, le=100, title='Jingle volume',
                                  description='Percent of the current volume (empty: 100)')


class Jingle(CoreModule):
    """Plays the startup sound when the box is switched on and the shutdown sound when it is switched off."""

    name = 'jingle'
    interface_version = '1.0'
    concurrency = 'threadsafe'
    settings = JingleSettings

    def __init__(self):
        self._ctx = None
        self._executor = None
        self._stopping = threading.Event()

    def start(self, ctx) -> None:
        self._ctx = ctx
        self._executor = ctx.executor('sound')

    def settings_changed(self, changed):
        return True

    def _volume(self) -> int:
        volume = self._ctx.config.get('volume', default=None)
        return 100 if volume is None else max(0, min(100, int(volume)))

    def _play(self, sound: str, key: str = 'startup_sound') -> None:
        try:
            play_file(str(sound_path(sound, key)), self._volume(), should_stop=self._stopping.is_set)
        except Exception as error:
            logger.error(f"Could not play '{sound}': {error.__class__.__name__}: {error}")

    def ready(self) -> None:
        from lauschkiste.box.restart import started_again
        sound = self._ctx.config.get('startup_sound', default='default')
        if started_again():
            logger.info('No startup sound: this is a restart')
        elif sound:
            self._executor.submit(self._play, sound)

    def stop(self):
        sound = self._ctx.config.get('shutdown_sound', default='default')
        from lauschkiste.box.restart import starts_again
        from lauschkiste.daemon import shutdown_signal
        if shutdown_signal() != signal.SIGINT and not starts_again() and sound:
            done = threading.Thread(target=self._play, args=(sound, 'shutdown_sound'), name='jingle.shutdown', daemon=True)
            done.start()
            done.join(SHUTDOWN_SOUND_TIMEOUT)
        self._stopping.set()
        return []

    @action()
    def play(self, sound: str) -> None:
        """Play a sound file (path relative to the home directory or absolute)."""
        if not sound_path(sound).is_file():
            raise OperationError(404, 'unknown_sound', f"Sound file '{sound}' not found")
        self._executor.submit(self._play, sound)
