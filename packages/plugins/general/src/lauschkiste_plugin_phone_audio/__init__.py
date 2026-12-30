"""Phones play over Bluetooth, the box is their loudspeaker; the web app or a card chooses the phone.

``lauschctl setup bluetooth`` prepares the system (BlueZ and PipeWire) and enables the plugin. See
documentation/developers/phone-audio.md.
"""

import logging
import socket
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from pydantic import BaseModel, Field

import lauschkiste.common.paths
import lauschkiste.common.statefile as statefile
from lauschkiste.framework import OperationError, Plugin, action, event, query
from lauschkiste_plugin_phone_audio.backend import BACKEND, PhoneBackend, raw_status
from lauschkiste_plugin_phone_audio.bluez import ADAPTER, CONTROL, DEVICE, PLAYER, TRANSPORT, Bluez, BluezError
from lauschkiste_plugin_phone_audio.sound import PhoneSound

logger = logging.getLogger('lauschkiste.phone_audio')

STATE_FILE = 'settings/phone_audio.json'
CONNECT_SOUND = Path(__file__).parent / 'connected.wav'
AUDIO_SOURCE_UUID = '0000110a-0000-1000-8000-00805f9b34fb'
AUTO, OFF = 'auto', 'off'
CONNECT_TIMEOUT_SEC = 30.0
#: A phone that sends sound without saying that it plays: a notification if it is shorter than this
UNANNOUNCED_SEC = 5.0
#: A phone that goes on this long after it was told to stop is disconnected
STOP_TIMEOUT_SEC = 5.0
#: A phone that is silent this long gives the player back
IDLE_SEC = 300.0
POSITION_REFRESH_SEC = 10.0
RETRY_SEC = 30.0
#: How often to look for the sound of a phone that has just begun to send, and for how long
SOUND_RETRY_SEC, SOUND_WAIT_SEC = 0.1, 5.0


class PhoneAudioSettings(BaseModel):
    device_name: str = Field('', max_length=60, title='Name of the box',
                             description='Shown in the Bluetooth settings of the phone (empty: its name in the network)')
    pairing_minutes: int = Field(2, ge=1, le=10, title='Pairing stays open (minutes)')
    connect_sound: str = Field('default', title='Sound when a phone connects',
                               description="Played while the box plays: 'default', a file in the home, or empty for none")


class Phone(BaseModel):
    #: Bluetooth address
    id: str
    name: str
    connected: bool
    connecting: bool = False
    playing: bool = False


class PhoneAudioStatus(BaseModel):
    #: false without a Bluetooth adapter or service
    available: bool
    #: The id of a phone, 'auto' or 'off'
    choice: str
    phones: List[Phone]
    #: The phone that was chosen last could not be reached
    unreachable: Optional[str] = None
    #: Seconds the box can still be paired, None if it can't
    pairing_seconds: Optional[int] = None


class PhoneAudio(Plugin):
    """Phones play over Bluetooth, the box is their loudspeaker."""

    name = 'phone_audio'
    title = 'Phones (Bluetooth)'
    interface_version = '1.0'
    requires = ('player', 'jingle')
    concurrency = 'threadsafe'
    settings = PhoneAudioSettings

    changed = event('changed', PhoneAudioStatus)

    def __init__(self, bluez: Callable[..., Any] = Bluez, now: Callable[[], float] = time.monotonic,
                 sound: Callable[[], Any] = PhoneSound):
        self._ctx: Any = None
        self._now = now
        self._bluez: Any = bluez(self._on_change, self._authorize)
        self._sound: Any = sound()
        self._backend = PhoneBackend(self._command, self._wake_up)
        self._lock = threading.RLock()
        self._wake = threading.Event()
        self._stopped = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._connector: Any = None
        self._path = lauschkiste.common.paths.resolve(STATE_FILE)
        self._choice = AUTO
        #: In 'auto': the phone that has the box
        self._holder: Optional[str] = None
        self._last: Optional[str] = None
        #: The phone the box is connecting
        self._target: Optional[str] = None
        self._unreachable: Optional[str] = None
        self._pair_until: Optional[float] = None
        self._paired: set = set()
        self._adapter: Optional[str] = None
        self._power_tried = float('-inf')
        self._published: Any = None
        self._stop_since: Optional[float] = None
        #: The connected phone that was noticed already
        self._noticed: Optional[str] = None
        self._reset_playback()

    def _reset_playback(self) -> None:
        self._transport_since: Optional[float] = None
        #: The phone said that it plays since it began to send sound
        self._announced = False
        self._sound_missing = False
        self._silent_since = self._now()
        self._position_key: Any = None
        self._position: Tuple[Optional[float], float] = (None, 0.0)

    # -- lifecycle ------------------------------------------------------------------------------

    def start(self, ctx) -> None:
        self._ctx = ctx
        self._path = lauschkiste.common.paths.resolve(STATE_FILE)
        saved = statefile.read_json(self._path)
        self._choice = str(saved.get('choice') or AUTO)
        self._last = saved.get('last')
        self._connector = ctx.executor('connect')
        ctx.modules.player.backends.register(BACKEND, self._backend)

    def ready(self) -> None:
        self._thread = threading.Thread(target=self._run, name='phone_audio.watch', daemon=True)
        self._thread.start()

    def stop(self) -> List[threading.Thread]:
        self._stopped.set()
        self._wake.set()
        try:
            self._close_pairing()
        except BluezError as error:
            logger.debug(f"Pairing could not be closed: {error}")
        self._bluez.close()
        return [self._thread] if self._thread else []

    def settings_changed(self, changed: Dict[str, Any]) -> bool:
        if 'device_name' in changed:
            self._adapter = None
            self._wake_up()
        return True

    def _save(self) -> None:
        try:
            statefile.write_json(self._path, {'choice': self._choice, 'last': self._last})
        except OSError as error:
            logger.error(f"Could not save the chosen phone: {error}")

    # -- what BlueZ knows -----------------------------------------------------------------------

    def _devices(self) -> List[Tuple[str, Dict[str, Any]]]:
        """(path, properties) of the paired phones."""
        return [(path, device) for path, device in self._bluez.find(DEVICE)
                if device.get('Paired') and AUDIO_SOURCE_UUID in (device.get('UUIDs') or [])]

    def _phones(self) -> List[Phone]:
        return [Phone(id=device['Address'], name=str(device.get('Alias') or device['Address']),
                      connected=bool(device.get('Connected')), connecting=device['Address'] == self._target)
                for _, device in self._devices()]

    def _device(self, address: Optional[str]) -> Optional[Tuple[str, Dict[str, Any]]]:
        return next((entry for entry in self._devices() if entry[1]['Address'] == address), None)

    def _is_connected(self, address: Optional[str]) -> bool:
        """Also for a phone that has just paired and did not say yet what it can do."""
        return any(device.get('Connected') and device.get('Address') == address for _, device in self._bluez.find(DEVICE))

    def _playing_phone(self) -> Optional[Tuple[str, Dict[str, Any]]]:
        """The phone that may play and is connected."""
        return next((entry for entry in self._devices()
                     if entry[1].get('Connected') and self._allowed(entry[1]['Address'])), None)

    def _allowed(self, address: str) -> bool:
        with self._lock:
            if address == self._target:
                return True
            if self._choice == AUTO:
                return self._holder in (None, address)
            return self._choice == address

    def _authorize(self, request: str, path: str) -> bool:
        """A device wants to pair or connect (called from the D-Bus thread)."""
        device = self._bluez.properties(path, DEVICE)
        address = str(device.get('Address') or path.rsplit('/dev_', 1)[-1].replace('_', ':'))
        with self._lock:
            pairing = self._pair_until is not None and address not in self._paired
            allowed = pairing if request == 'pair' else pairing or self._allowed(address)
        logger.info(f"{device.get('Alias') or address} wants to {request}: {'yes' if allowed else 'no'}")
        return allowed

    def _on_change(self) -> None:
        """Called from the D-Bus thread. A phone paired in the pairing window gets the box."""
        if self._bluez.available:
            with self._lock:
                paired = {str(device.get('Address')) for _, device in self._bluez.find(DEVICE) if device.get('Paired')}
                new = paired - self._paired
                if new and self._pair_until is not None:
                    self._holder = new.pop()
                    if self._choice != AUTO:
                        self._choice = self._holder
                    self._pair_until = self._now()
                self._paired = paired
        self._wake_up()

    def _wake_up(self) -> None:
        self._wake.set()

    # -- keeping the choice ---------------------------------------------------------------------

    def _open(self) -> None:
        try:
            self._bluez.open()
        except Exception as error:
            logger.error(f"Bluetooth is not available: {error}")
        self._paired = {phone.id for phone in self._phones()}
        self._check()
        self._connector.submit(self._reconnect)

    def _run(self) -> None:
        self._open()
        while not self._stopped.is_set():
            busy = self._backend.active or self._pair_until is not None or self._transport_since is not None
            self._wake.wait(SOUND_RETRY_SEC if self._sound_missing else 1.0 if busy else RETRY_SEC)
            self._wake.clear()
            if self._stopped.is_set():
                return
            self._check()

    def _check(self) -> None:
        try:
            self.tick()
        except Exception:
            logger.exception('The phones could not be checked')

    def tick(self) -> None:
        """Bring the box in line with the choice and the player in line with the phone."""
        try:
            if self._bluez.available:
                self._prepare_adapter()
                if self._pair_until is not None and self._now() >= self._pair_until:
                    self._close_pairing()
                self._enforce()
        except BluezError as error:
            logger.warning(f"Bluetooth: {error}")
        self._follow_playback()
        self._publish()

    def _prepare_adapter(self) -> None:
        adapter = next(iter(self._bluez.find(ADAPTER)), None)
        if adapter is None:
            self._adapter = None
            return
        path, properties = adapter
        if path != self._adapter:
            self._power_tried = float('-inf')
        if not properties.get('Powered') and self._now() - self._power_tried >= RETRY_SEC:
            self._power_tried = self._now()
            self._bluez.set(path, ADAPTER, 'Powered', 'b', True)
        if path != self._adapter:
            self._adapter = path
            name = str(self._ctx.config.get('device_name', default='') or '').strip() or socket.gethostname()
            self._bluez.set(path, ADAPTER, 'Alias', 's', name)
            if self._pair_until is None:
                self._bluez.set(path, ADAPTER, 'Discoverable', 'b', False)
                self._bluez.set(path, ADAPTER, 'Pairable', 'b', False)

    def _enforce(self) -> None:
        """Only the allowed phone stays connected; BlueZ asks about every connection of a phone (none is trusted)."""
        devices = self._devices()
        for path, device in devices:
            if device.get('Trusted'):
                self._bluez.set(path, DEVICE, 'Trusted', 'b', False)
        connected = [device['Address'] for _, device in devices if device.get('Connected')]
        with self._lock:
            if self._target is not None:
                return
            if self._holder not in connected and not self._is_connected(self._holder):
                self._holder = connected[0] if connected else None
            keep = self._holder if self._choice == AUTO else self._choice
            if keep in connected and keep != self._last:
                self._last = keep
                self._save()
        for path, device in devices:
            if device.get('Connected') and device['Address'] != keep:
                self._bluez.send(path, DEVICE, 'Disconnect')

    def _reconnect(self) -> None:
        """After the start: connect the phone that had the box."""
        address = self._last if self._choice == AUTO else self._choice
        device = self._device(address)
        if device is None or any(phone.connected for phone in self._phones()):
            return
        try:
            self._bluez.call(device[0], DEVICE, 'Connect', timeout=CONNECT_TIMEOUT_SEC)
        except BluezError as error:
            logger.info(f"{device[1].get('Alias')} is not there: {error}")

    def _connect(self, address: str) -> None:
        """Connect the chosen phone while the current one plays on; without success everything stays as it was."""
        device = self._device(address)
        if self._target != address:
            return
        error: Optional[BluezError] = None
        try:
            if device is None:
                raise BluezError('unknown')
            self._bluez.call(device[0], DEVICE, 'Connect', timeout=CONNECT_TIMEOUT_SEC)
        except BluezError as failed:
            if not failed.name.endswith('AlreadyConnected'):
                error = failed
        with self._lock:
            if self._target != address:
                return
            self._target = None
            if error is None:
                self._choose(address)
            else:
                logger.info(f"{address} could not be connected: {error}")
                self._unreachable = address
        self._wake_up()

    def _choose(self, choice: str) -> None:
        with self._lock:
            self._choice = choice
            self._target = None
            self._unreachable = None
            if choice == OFF and self._pair_until is not None:
                self._pair_until = self._now()
            if choice not in (AUTO, OFF):
                self._holder = choice
            self._save()

    def _close_pairing(self) -> None:
        with self._lock:
            was_open, self._pair_until = self._pair_until is not None, None
            if was_open:
                self._save()
        if was_open and self._adapter:
            self._bluez.set(self._adapter, ADAPTER, 'Discoverable', 'b', False)
            self._bluez.set(self._adapter, ADAPTER, 'Pairable', 'b', False)

    # -- the player -----------------------------------------------------------------------------

    def _media_player(self, path: str) -> Tuple[Optional[str], Dict[str, Any]]:
        """The media player the phone controls right now; apps come and go, so there can be several."""
        players = dict(self._bluez.find(PLAYER, path))
        current = self._bluez.properties(path, CONTROL).get('Player')
        if current in players:
            return current, players[current]
        return next(reversed(players.items()), (None, {}))

    def _command(self, name: str) -> None:
        phone = self._playing_phone()
        if phone is None:
            return
        player, _ = self._media_player(phone[0])
        self._bluez.send(player or phone[0], PLAYER if player else CONTROL, name)

    def _sounding(self, path: str, status: Optional[str]) -> bool:
        """Does the phone send more than the sound of a notification?"""
        now = self._now()
        if not any(transport.get('State') == 'active' for _, transport in self._bluez.find(TRANSPORT, path)):
            self._transport_since = None
            self._announced = False
            return False
        if self._transport_since is None:
            self._transport_since = now
        if status in (None, 'playing', 'forward-seek', 'reverse-seek'):
            self._announced = True
            return True
        return not self._announced and now - self._transport_since >= UNANNOUNCED_SEC

    def _elapsed(self, player: Optional[str], properties: Dict[str, Any], playing: bool) -> Optional[float]:
        """The position; BlueZ announces it only when something changes, so it is counted on in between."""
        if player is None:
            return None
        now = self._now()
        track = properties.get('Track') or {}
        key = (player, properties.get('Status'), properties.get('Position'), track.get('Title'), track.get('Item'))
        if key != self._position_key or (playing and now - self._position[1] >= POSITION_REFRESH_SEC):
            self._position_key = key
            try:
                value = self._bluez.get(player, PLAYER, 'Position')
            except BluezError:
                value = properties.get('Position')
            self._position = (value / 1000 if isinstance(value, int) and value < 0xFFFFFFFF else None, now)
        position, since = self._position
        return position if position is None or not playing else position + now - since

    def _follow_playback(self) -> None:
        phone = self._playing_phone() if self._bluez.available else None
        if phone is None:
            self._noticed = None
            self._reset_playback()
            self._backend.stopping = False
            self._backend.update({'state': 'stop'})
            self._give_back()
            return
        path, device = phone
        self._notice(device['Address'])
        player, properties = self._media_player(path)
        sounding = self._sounding(path, properties.get('Status'))
        if self._backend.stopping:
            self._enforce_stop(path, sounding)
        if sounding and not self._backend.stopping and self._box_plays():
            self._backend.stopping = True
            self._stop_since = self._now()
            self._command('Pause')
            logger.info(f"{device.get('Alias')} has to wait: the box plays")
        playing = sounding and not self._backend.stopping
        self._backend.update(raw_status('play' if playing else 'pause', str(device.get('Alias') or ''),
                                        properties.get('Track') or {}, self._elapsed(player, properties, playing)))
        if playing:
            self._silent_since = self._now()
            if not self._backend.active:
                logger.info(f"{device.get('Alias')} gets the box: nothing plays")
                self._ctx.modules.player.select_backend(BACKEND, pause=True)
        elif self._now() - self._silent_since >= IDLE_SEC:
            self._give_back()
        self._let_through()

    def _let_through(self) -> None:
        """Only the phone that has the box is heard."""
        if self._transport_since is None:
            self._sound_missing = False
            return
        found = self._sound.set_muted(not self._backend.active or self._backend.stopping)
        self._sound_missing = not found and self._now() - self._transport_since < SOUND_WAIT_SEC

    def _box_plays(self) -> bool:
        return not self._backend.active and self._ctx.modules.player.playerstatus().state == 'play'

    def _notice(self, address: str) -> None:
        """A phone that connects while the box plays has to wait; a sound tells that it is there."""
        if address == self._noticed:
            return
        self._noticed = address
        sound = str(self._ctx.config.get('connect_sound', default='default') or '')
        if sound and self._box_plays():
            try:
                self._ctx.modules.jingle.play(str(CONNECT_SOUND) if sound == 'default' else sound)
            except Exception as error:
                logger.warning(f"Could not play '{sound}': {error}")

    def _enforce_stop(self, path: str, sounding: bool) -> None:
        if self._stop_since is None:
            self._stop_since = self._now()
        if not sounding:
            self._backend.stopping = False
            self._stop_since = None
        elif self._now() - self._stop_since >= STOP_TIMEOUT_SEC:
            logger.info('The phone does not stop: disconnecting it')
            self._stop_since = None
            self._bluez.send(path, DEVICE, 'Disconnect')

    def _give_back(self) -> None:
        """The box's own content is in the player again, paused where the phone interrupted it."""
        if self._backend.active:
            player = self._ctx.modules.player
            player.select_backend(player.get_default_backend().name, pause=True)

    # -- operations -----------------------------------------------------------------------------

    def _status(self) -> PhoneAudioStatus:
        with self._lock:
            phones = self._phones()
            playing = self._playing_phone()
            sounding = self._backend.playerstatus()['state'] == 'play'
            for phone in phones:
                phone.playing = sounding and playing is not None and phone.id == playing[1]['Address']
            remaining = None if self._pair_until is None else max(0, round(self._pair_until - self._now()))
            powered = any(adapter.get('Powered') for _, adapter in self._bluez.find(ADAPTER))
            return PhoneAudioStatus(available=self._bluez.available and powered,
                                    choice=self._choice, phones=phones, unreachable=self._unreachable,
                                    pairing_seconds=remaining)

    def _publish(self) -> PhoneAudioStatus:
        status = self._status()
        key = (status.model_dump(exclude={'pairing_seconds'}), self._pair_until)
        if key != self._published:
            self._published = key
            self._ctx.publish(self.changed, status)
        return status

    def _known(self, phone: str) -> Tuple[str, Dict[str, Any]]:
        device = self._device(phone.upper())
        if device is None:
            raise OperationError(404, 'unknown_phone', f"No paired phone '{phone}'")
        return device

    @query(path='/status')
    def get_status(self) -> PhoneAudioStatus:
        """The paired phones and which one may play."""
        return self._status()

    @action()
    def select(self, phone: str) -> PhoneAudioStatus:
        """Choose the phone that may play: the id of a phone, 'auto' (the first that connects) or 'off'."""
        if phone in (AUTO, OFF):
            self._choose(phone)
        else:
            _, device = self._known(phone)
            address = device['Address']
            if device.get('Connected'):
                self._choose(address)
            else:
                with self._lock:
                    self._target, self._unreachable = address, None
                self._connector.submit(self._connect, address)
        self._wake_up()
        return self._publish()

    @action()
    def play(self) -> PhoneAudioStatus:
        """Switch from what the box plays, which pauses, to the connected phone."""
        if self._playing_phone() is None:
            raise OperationError(409, 'no_phone', 'No phone is connected')
        self._silent_since = self._now()
        self._ctx.modules.player.select_backend(BACKEND, pause=True)
        self._backend.play()
        self._wake_up()
        return self._publish()

    @action()
    def pair(self, minutes: Optional[int] = None) -> PhoneAudioStatus:
        """Let a new phone pair for a few minutes; the first one that does gets the box."""
        if not self._bluez.available or not self._adapter:
            raise OperationError(409, 'no_bluetooth', "Bluetooth is off; run 'lauschctl setup bluetooth' on the box")
        minutes = max(1, min(int(minutes or self._ctx.config.get('pairing_minutes', default=2)), 10))
        with self._lock:
            if self._choice == OFF:
                self._choose(AUTO)
            self._pair_until = self._now() + minutes * 60
        try:
            for name, signature, value in (('PairableTimeout', 'u', minutes * 60), ('DiscoverableTimeout', 'u', minutes * 60),
                                           ('Pairable', 'b', True), ('Discoverable', 'b', True)):
                self._bluez.set(self._adapter, ADAPTER, name, signature, value)
        except BluezError as error:
            self._pair_until = None
            raise OperationError(502, 'bluetooth_failed', f"Bluetooth: {error}") from None
        self._wake_up()
        return self._publish()

    @action()
    def stop_pairing(self) -> PhoneAudioStatus:
        """No new phone can pair any more."""
        try:
            self._close_pairing()
        except BluezError as error:
            raise OperationError(502, 'bluetooth_failed', f"Bluetooth: {error}") from None
        return self._publish()

    @action()
    def rename(self, phone: str, name: str) -> PhoneAudioStatus:
        """Give a phone another name in the web app; an empty one restores its own."""
        path, _ = self._known(phone)
        try:
            self._bluez.set(path, DEVICE, 'Alias', 's', name.strip()[:60])
        except BluezError as error:
            raise OperationError(502, 'bluetooth_failed', f"Bluetooth: {error}") from None
        return self._publish()

    @action()
    def forget(self, phone: str) -> PhoneAudioStatus:
        """Remove a paired phone; it has to pair again to play."""
        path, device = self._known(phone)
        try:
            self._bluez.call(path.rsplit('/', 1)[0], ADAPTER, 'RemoveDevice', 'o', (path,))
        except BluezError as error:
            raise OperationError(502, 'bluetooth_failed', f"Bluetooth: {error}") from None
        with self._lock:
            if self._choice == device['Address']:
                self._choose(AUTO)
        self._wake_up()
        return self._publish()
