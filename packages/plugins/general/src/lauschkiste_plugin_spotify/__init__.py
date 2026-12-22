"""Spotify through Spotify Connect (Premium account needed).

The box shows up in the Spotify app as a speaker. Cards start a playlist, album or show with
``player.play_album`` (``provider: spotify``, ``content_uri: spotify:playlist:...``). The account's playlists and saved
albums are listed in Library, Music (source "Spotify"). The plugin runs go-librespot
(https://github.com/devgianlu/go-librespot), which has to be installed on the box.

Enable with::

    plugins:
      spotify:
        device_name: Lauschkiste
"""

import logging
from typing import Optional

from pydantic import BaseModel, Field

import lauschkiste.common.paths
from lauschkiste.contract import Plugin, query
from lauschkiste_plugin_spotify.backend import SpotifyBackend
from lauschkiste_plugin_spotify.client import ReceiverClient, ReceiverError
from lauschkiste_plugin_spotify.process import Receiver, receiver_config
from lauschkiste_plugin_spotify.source import SpotifySource

logger = logging.getLogger('lauschkiste.spotify')

BACKEND = 'spotify'


class SpotifySettings(BaseModel):
    binary: str = Field('go-librespot', title='Receiver program',
                        description='The go-librespot program (name or full path)')
    device_name: str = Field('Lauschkiste', title='Name in the Spotify app')
    bitrate: int = Field(160, title='Quality (kbit/s)', description='96, 160 or 320')
    initial_volume: int = Field(50, ge=0, le=100, title='Volume at start (percent)')
    audio_backend: str = Field('alsa', title='Sound output', description='alsa or pulseaudio (also PipeWire)')
    audio_device: str = Field('', title='Sound device', description='Empty: the default device')
    api_port: int = Field(3678, ge=1024, le=65535, title='Port of the receiver\'s control interface',
                          description='Only reachable from the box itself')


class ReceiverStatus(BaseModel):
    installed: bool
    running: bool
    error: Optional[str] = None
    account: Optional[str] = None


class Spotify(Plugin):
    """Plays Spotify (Premium) on the box: from the Spotify app, and from cards."""

    name = 'spotify'
    title = 'Spotify'
    interface_version = '1.1'
    requires = {'player': '>=8.0,<9', 'library': '>=1.2,<2'}
    settings = SpotifySettings

    def __init__(self):
        self._receiver: Optional[Receiver] = None
        self._client: Optional[ReceiverClient] = None
        self._backend: Optional[SpotifyBackend] = None
        self._source: Optional[SpotifySource] = None

    def start(self, ctx) -> None:
        self._ctx = ctx
        self._start_receiver()
        ctx.modules.player.backends.register(BACKEND, self._backend)
        ctx.modules.library.sources.register(BACKEND, self._source)

    def _start_receiver(self) -> None:
        config = self._ctx.config
        port = int(config.get('api_port', default=3678))
        if self._client is None:
            self._client = ReceiverClient(port)
        self._client.set_port(port)
        self._receiver = Receiver(config.get('binary', default='go-librespot'),
                                  lauschkiste.common.paths.resolve('settings/spotify'))
        self._receiver.start(receiver_config(
            device_name=config.get('device_name', default='Lauschkiste'), port=port,
            audio_backend=config.get('audio_backend', default='alsa'),
            audio_device=config.get('audio_device', default=''), bitrate=int(config.get('bitrate', default=160)),
            initial_volume=int(config.get('initial_volume', default=50))))
        if self._backend is None:
            self._backend = SpotifyBackend(
                self._client, positions_path=lauschkiste.common.paths.resolve('settings/spotify/positions.json'))
            self._source = SpotifySource(self._client)
        self._source.box_name = config.get('device_name', default='Lauschkiste')
        self._source.refresh()

    def settings_changed(self, changed) -> bool:
        if self._receiver is not None:
            self._receiver.stop()
        self._start_receiver()
        return True

    def stop(self):
        if self._backend is not None:
            self._backend.exit()
        if self._receiver is not None:
            self._receiver.stop()
        return []

    @query(path='/status')
    def status(self) -> ReceiverStatus:
        """Whether the receiver is installed and answers, and the account the box is connected to."""
        receiver = self._receiver
        if receiver is None or not receiver.found():
            return ReceiverStatus(installed=False, running=False, error=receiver.error if receiver else None)
        try:
            account = (self._client.status().get('username') or None)
        except ReceiverError as error:
            return ReceiverStatus(installed=True, running=False, error=receiver.error or str(error))
        return ReceiverStatus(installed=True, running=True, account=account)
