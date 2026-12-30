"""A button that shuts the box down cleanly, and a pin that cuts the power once it is down.

Preset ``signal``: only listens to one pin driven by external hardware (a soft button, a power
management board). The box shuts down when the signal was active for the hold time and then goes
inactive again; shorter signals are ignored, and so is a signal that is already active at start-up
(the press that powered the box on): listening starts once the pin was inactive and the settle time
has passed. There is no power-off pin; the hardware cuts the power itself.

The power-off pin is driven by the boot configuration (``gpio-poweroff`` on a Raspberry Pi,
written by ``lauschctl setup``) after the system has halted; Lauschkiste only watches the button
and shuts down through the ``hardware`` module. Preset ``onoff_shim``: Pimoroni OnOff SHIM, button
on GPIO17, power-off on GPIO4.
"""

import logging
import threading
import time
from typing import Any, List, Literal, Optional, Tuple

from pydantic import BaseModel, Field, field_validator, model_validator

from lauschkiste.framework import Plugin
from lauschkiste.modules.hardware.module import Claim

from lauschkiste_plugin_peripherals.gpio import Pins, pin_field

logger = logging.getLogger('lauschkiste.power_button')

PRESETS = {'onoff_shim': ('GPIO17', 'GPIO4')}
SIGNAL_PIN = 'GPIO4'
HOLD_DEFAULTS = {'signal': 1.5}


class PowerButtonSettings(BaseModel):
    preset: Literal['onoff_shim', 'custom', 'signal'] = Field(
        'onoff_shim', title='Hardware',
        description='OnOff SHIM: button GPIO17, power-off GPIO4. External signal: only listens to one pin')
    button_pin: Optional[str] = pin_field('Button pin', 'Custom only; pressed connects it to ground', default=None)
    poweroff_pin: Optional[str] = pin_field('Power-off pin', 'Custom only; pulled low once the system has halted',
                                            default=None)
    hold_time: Optional[float] = Field(None, ge=0, le=10, title='Press for (seconds)',
                                       description='How long the button must be pressed to shut down '
                                                   '(default 0.5, external signal 1.5)')
    active_state: Literal['low', 'high'] = Field('low', title='Active level',
                                                 description='External signal only: level that counts as active')
    pull: Literal['none', 'up', 'down'] = Field('none', title='Pull resistor',
                                                description='External signal only: internal pull resistor')
    bounce_time: float = Field(0.05, ge=0, le=1, title='Debounce (seconds)', description='External signal only')
    settle_time: float = Field(2.0, ge=0, le=60, title='Settle time (seconds)',
                               description='External signal only: wait after start-up before listening')

    @model_validator(mode='after')
    def _pull_matches_level(self):
        if self.preset == 'signal' and ((self.pull == 'up' and self.active_state == 'high')
                                        or (self.pull == 'down' and self.active_state == 'low')):
            raise ValueError('A pull-up needs the active level low, a pull-down needs high')
        return self

    @field_validator('button_pin', 'poweroff_pin', mode='before')
    @classmethod
    def _pin_text(cls, value):
        return None if value is None else str(value)


def pins_of(config) -> Tuple[Optional[str], Optional[str]]:
    """(button pin, power-off pin) of the preset or the custom settings."""
    preset = config.get('preset', 'onoff_shim')
    if preset in PRESETS:
        return PRESETS[preset]
    if preset == 'signal':
        return config.get('button_pin') or SIGNAL_PIN, None
    return config.get('button_pin'), config.get('poweroff_pin')


class PowerButtonClaims:
    def __init__(self, ctx):
        self._ctx = ctx

    def claims(self) -> List[Claim]:
        button, poweroff = pins_of(self._ctx.config.as_dict())
        result = []
        if button:
            result.append(Claim(resource=button, owner='power_button', purpose='power button'))
        if poweroff:
            result.append(Claim(resource=poweroff, owner='power_button', purpose='power off'))
        return result


class PowerButton(Plugin):
    """Power button: shut down cleanly on a press, cut the power afterwards (e.g. Pimoroni OnOff SHIM)."""

    name = 'power_button'
    setup_kind = 'peripheral'
    title = 'Power button'
    caution = ('Experimental, hardly tested on real hardware. Test switching off with your board before you close the '
               'box.')
    interface_version = '1.2'
    needs = ('gpio', 'poweroff')
    requires = {'hardware': '>=3.0,<4'}
    extras = ('gpio',)
    settings = PowerButtonSettings
    pin_factory = None

    def __init__(self):
        self._ctx: Any = None
        self._button = None
        self._stopping = threading.Event()
        self._thread = None

    def start(self, ctx) -> None:
        self._ctx = ctx
        ctx.modules.hardware.claims.register('power_button', PowerButtonClaims(ctx))

    def ready(self) -> None:
        config = self._ctx.config.as_dict()
        button, _ = pins_of(config)
        if not button:
            logger.warning('No button pin configured')
            return
        import gpiozero
        pins = Pins(self._ctx.modules.hardware, self.pin_factory)
        line = pins.line(button)
        preset = config.get('preset', 'onoff_shim')
        hold = config.get('hold_time')
        hold = float(HOLD_DEFAULTS.get(preset, 0.5) if hold is None else hold)
        if preset == 'signal':
            self._listen_to_signal(pins, line, config, hold)
            logger.info(f"Shutdown signal on {button}")
            return
        self._button = gpiozero.Button(line, pull_up=True, hold_time=max(hold, 0.01), **pins.kwargs())
        if hold > 0:
            self._button.when_held = self._shutdown
        else:
            self._button.when_pressed = self._shutdown
        logger.info(f"Power button on {button}")

    def _listen_to_signal(self, pins, line, config, hold) -> None:
        import gpiozero
        pull = {'none': None, 'up': True, 'down': False}[config.get('pull', 'none')]
        kwargs = {'pull_up': pull}
        if pull is None:
            kwargs['active_state'] = config.get('active_state', 'low') == 'high'
        bounce = float(config.get('bounce_time', 0.05))
        self._button = gpiozero.Button(line, bounce_time=bounce or None, **kwargs, **pins.kwargs())
        self._thread = threading.Thread(target=self._watch_signal, args=(hold, float(config.get('settle_time', 2.0))),
                                        name='power_button', daemon=True)
        self._thread.start()

    def _sleep(self, seconds: float) -> bool:
        """Sleep; False once the plugin stops."""
        return not self._stopping.wait(seconds)

    def _watch_signal(self, hold: float, settle: float) -> None:
        button = self._button
        try:
            # A signal that is already active (the press that powered the box on) is ignored
            while button.is_active:
                if not self._sleep(0.1):
                    return
            if not self._sleep(settle):
                return
            while not self._stopping.is_set():
                if not button.is_active:
                    if not self._sleep(0.02):
                        return
                    continue
                start = time.monotonic()
                while button.is_active and not self._stopping.is_set():
                    time.sleep(0.02)
                if time.monotonic() - start >= hold and not self._stopping.is_set():
                    if self._shutdown():
                        return
        except Exception as error:  # the button is closed while stopping
            if not self._stopping.is_set():
                logger.error(f"Shutdown signal watcher failed: {error}")

    def stop(self):
        self._stopping.set()
        if self._button is not None:
            self._button.close()
        return []

    def _shutdown(self) -> bool:
        logger.info('Power button / shutdown signal: shutting down')
        try:
            self._ctx.modules.hardware.shutdown()
        except Exception as error:
            logger.error(f"Could not shut down: {error}")
            return False
        return True
