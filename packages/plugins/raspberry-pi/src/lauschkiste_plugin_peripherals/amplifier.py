"""Amplifier control: mute and shut down a PAM8403 (or any amplifier with active-low MUTE and SHDN inputs).

Two GPIO pins drive the amplifier's inputs; a high level switches the amplifier on, a low level mutes
or shuts it down:

========================  ====  ====
State                     SHDN  MUTE
========================  ====  ====
Playing                   high  high
Paused or stopped         high  low
Idle, booting, shut down  low   low
========================  ====  ====

The startup and shutdown sounds of the ``jingle`` module count as playing, so they are heard too.

Playing wakes the amplifier (SHDN high) and unmutes it ``unmute_delay`` seconds later, so the wake-up
pop is not heard. Pause and stop mute it after ``mute_delay`` seconds, and after ``idle_timeout``
seconds without playing it is shut down (muted first). Stopping the plugin (shutdown of the box) mutes
first, then shuts the amplifier down.

Both pins should have external pull-downs so the amplifier stays off while the Pi boots (the SHDN input
of the PAM8403 has an internal pull-up).
"""

import logging
import threading
import time
from typing import Any, Callable, List, Optional

from pydantic import BaseModel, Field, field_validator, model_validator

from lauschkiste.box.hardware import Claim
from lauschkiste.contract import Plugin

from lauschkiste_plugin_peripherals.gpio import Pins, pin_field

logger = logging.getLogger('lauschkiste.amplifier')

#: Pause between muting and shutting down when the plugin stops
STOP_GAP = 0.05
#: How long the amplifier stays on when the box stops, for the shutdown sound (the jingle module waits 3 s for it)
SHUTDOWN_SOUND_HOLD = 3.5


class AmplifierSettings(BaseModel):
    shdn_pin: Optional[str] = pin_field('Shutdown pin (SHDN)', 'Connected to SHDN of the amplifier (low = shut down)',
                                        default=None)
    mute_pin: Optional[str] = pin_field('Mute pin (MUTE)', 'Connected to MUTE of the amplifier (low = muted)',
                                        default=None)
    unmute_delay: float = Field(0.1, ge=0, le=5, title='Unmute delay (seconds)',
                                description='Wait between waking the amplifier and unmuting it')
    mute_delay: float = Field(1.0, ge=0, le=60, title='Mute delay (seconds)',
                              description='Wait between pause or stop and muting')
    idle_timeout: float = Field(60.0, ge=0, le=86400, title='Idle timeout (seconds)',
                                description='Time without playing before the amplifier is shut down')

    @field_validator('shdn_pin', 'mute_pin', mode='before')
    @classmethod
    def _pin_text(cls, value):
        return None if value is None or value == '' else str(value)

    @model_validator(mode='after')
    def _distinct_pins(self):
        if self.shdn_pin and self.shdn_pin == self.mute_pin:
            raise ValueError('The shutdown and the mute pin must be different')
        return self


class AmplifierControl:
    """The state machine: pin levels follow the player state, with delays.

    ``shdn`` and ``mute`` are objects with ``on()``/``off()`` (high/low); ``on`` is the amplifier running.
    """

    def __init__(self, shdn, mute, unmute_delay: float, mute_delay: float, idle_timeout: float,
                 timer: Callable[..., Any] = threading.Timer):
        self._shdn = shdn
        self._mute = mute
        self._unmute_delay = unmute_delay
        self._mute_delay = mute_delay
        self._idle_timeout = idle_timeout
        self._timer = timer
        self._lock = threading.RLock()
        self._timers: List[Any] = []
        self._closed = False
        self.playing = False
        self._seen = False

    # The levels, for tests and status
    @property
    def awake(self) -> bool:
        return bool(self._shdn.value)

    @property
    def unmuted(self) -> bool:
        return bool(self._mute.value)

    def set_playing(self, playing: bool) -> None:
        with self._lock:
            if self._closed or playing == self.playing and self._seen:
                return
            self._seen = True
            self.playing = playing
            self._cancel()
            if playing:
                self._wake()
            else:
                self._after(self._mute_delay, self._silence)
                self._after(max(self._idle_timeout, self._mute_delay), self._sleep)

    def close(self) -> None:
        """Mute first, then shut down; the pins stay low."""
        with self._lock:
            self._closed = True
            self._cancel()
            self._mute.off()
        threading.Event().wait(STOP_GAP)
        with self._lock:
            self._shdn.off()

    def _after(self, delay: float, call: Callable[[], None]) -> None:
        timer = self._timer(delay, self._guarded, args=(call,))
        timer.daemon = True
        self._timers.append(timer)
        timer.start()

    def _guarded(self, call: Callable[[], None]) -> None:
        with self._lock:
            if not self._closed:
                call()

    def _cancel(self) -> None:
        for timer in self._timers:
            timer.cancel()
        self._timers.clear()

    def _wake(self) -> None:
        if not self._shdn.value:
            self._shdn.on()
            self._after(self._unmute_delay, self._mute.on)
        else:
            self._mute.on()

    def _silence(self) -> None:
        self._mute.off()

    def _sleep(self) -> None:
        self._mute.off()
        self._shdn.off()


class AmplifierClaims:
    def __init__(self, ctx):
        self._ctx = ctx

    def claims(self) -> List[Claim]:
        config = self._ctx.config.as_dict()
        result = []
        if config.get('shdn_pin'):
            result.append(Claim(resource=str(config['shdn_pin']), owner='amplifier', purpose='amplifier shutdown'))
        if config.get('mute_pin'):
            result.append(Claim(resource=str(config['mute_pin']), owner='amplifier', purpose='amplifier mute'))
        return result


class Amplifier(Plugin):
    """Mute the amplifier while nothing plays and shut it down when idle (PAM8403 MUTE and SHDN pins)."""

    name = 'amplifier'
    setup_kind = 'peripheral'
    title = 'Amplifier (mute, shutdown)'
    interface_version = '1.1'
    needs = ('gpio',)
    requires = {'hardware': '>=2.0,<3', 'player': '>=8.0,<9', 'jingle': '>=1.1,<2'}
    extras = ('gpio',)
    settings = AmplifierSettings
    pin_factory = None

    def __init__(self):
        self._ctx: Any = None
        self._control: Optional[AmplifierControl] = None
        self._devices: List[Any] = []
        self._player_playing = False
        self._sound_playing = False

    def start(self, ctx) -> None:
        self._ctx = ctx
        ctx.modules.hardware.claims.register('amplifier', AmplifierClaims(ctx))
        # Subscribe early: the startup sound may begin before the pins are open; ready() applies what was seen
        ctx.subscribe('player.status', self._on_status)
        ctx.subscribe('jingle.active', self._on_sound)

    def ready(self) -> None:
        config = self._ctx.config.as_dict()
        shdn_pin, mute_pin = config.get('shdn_pin'), config.get('mute_pin')
        if not shdn_pin or not mute_pin:
            logger.warning('Both the shutdown and the mute pin must be configured')
            return
        import gpiozero
        pins = Pins(self._ctx.modules.hardware, self.pin_factory)
        # Both low at first: shut down and muted
        shdn = gpiozero.DigitalOutputDevice(pins.line(shdn_pin), initial_value=False, **pins.kwargs())
        mute = gpiozero.DigitalOutputDevice(pins.line(mute_pin), initial_value=False, **pins.kwargs())
        self._devices = [mute, shdn]
        self._control = AmplifierControl(shdn, mute, float(config.get('unmute_delay', 0.1)),
                                         float(config.get('mute_delay', 1.0)), float(config.get('idle_timeout', 60.0)))
        self._apply()
        logger.info(f"Amplifier: shutdown {shdn_pin}, mute {mute_pin}")

    def stop(self):
        control, devices = self._control, self._devices
        self._control, self._devices = None, []
        if control is None:
            return []
        hold = SHUTDOWN_SOUND_HOLD if self._shutdown_sound() else 0.0
        if hold:
            # The jingle module stops after this one and plays the shutdown sound: keep the amplifier on for it
            control.set_playing(True)
        thread = threading.Thread(target=self._power_down, args=(control, devices, hold), name='amplifier.stop')
        thread.start()
        return [thread]

    def _shutdown_sound(self) -> bool:
        from lauschkiste.common import cfghandler
        try:
            return bool(cfghandler.get_handler('lauschkiste').get('jingle', 'shutdown_sound', default='default'))
        except Exception:
            return False

    @staticmethod
    def _power_down(control, devices, hold: float) -> None:
        time.sleep(hold)
        control.close()
        for device in devices:
            try:
                device.close()
            except Exception as error:
                logger.debug(f"Closing an amplifier pin failed: {error}")

    def _on_status(self, _topic: str, payload: Optional[Any]) -> None:
        if payload is None:
            return
        state = payload.get('state') if isinstance(payload, dict) else getattr(payload, 'state', None)
        self._player_playing = state == 'play'
        self._apply()

    def _on_sound(self, _topic: str, payload: Optional[Any]) -> None:
        if payload is None:
            return
        active = payload.get('active') if isinstance(payload, dict) else getattr(payload, 'active', None)
        self._sound_playing = bool(active)
        self._apply()

    def _apply(self) -> None:
        if self._control is not None:
            self._control.set_playing(self._player_playing or self._sound_playing)
