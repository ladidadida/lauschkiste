import time

import pytest
from pydantic import ValidationError

from lauschkiste_plugin_peripherals.amplifier import Amplifier, AmplifierControl, AmplifierSettings


class Pin:
    def __init__(self, log, name):
        self.value = 0
        self._log = log
        self._name = name

    def on(self):
        self.value = 1
        self._log.append(f'{self._name}=1')

    def off(self):
        self.value = 0
        self._log.append(f'{self._name}=0')


def wait(predicate, timeout=2.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline and not predicate():
        time.sleep(0.005)
    return predicate()


@pytest.fixture
def amp():
    log = []
    control = AmplifierControl(Pin(log, 'shdn'), Pin(log, 'mute'), unmute_delay=0.05, mute_delay=0.1, idle_timeout=0.3)
    control.log = log
    yield control
    control.close()


def test_starts_shut_down_and_muted(amp):
    assert not amp.awake and not amp.unmuted


def test_playing_wakes_first_and_unmutes_later(amp):
    amp.set_playing(True)
    assert amp.awake and not amp.unmuted
    assert wait(lambda: amp.unmuted)
    assert amp.log == ['shdn=1', 'mute=1']


def test_pause_mutes_after_the_mute_delay_and_stays_awake_until_idle(amp):
    amp.set_playing(True)
    assert wait(lambda: amp.unmuted)
    amp.set_playing(False)
    assert amp.unmuted and amp.awake
    assert wait(lambda: not amp.unmuted)
    assert amp.awake
    assert wait(lambda: not amp.awake)


def test_resuming_before_the_mute_delay_keeps_playing(amp):
    amp.set_playing(True)
    assert wait(lambda: amp.unmuted)
    amp.set_playing(False)
    amp.set_playing(True)
    time.sleep(0.4)
    assert amp.awake and amp.unmuted


def test_resuming_while_awake_unmutes_at_once(amp):
    amp.set_playing(True)
    assert wait(lambda: amp.unmuted)
    amp.set_playing(False)
    assert wait(lambda: not amp.unmuted)
    amp.set_playing(True)
    assert amp.awake and amp.unmuted


def test_idle_timeout_shorter_than_the_mute_delay_still_mutes_first():
    log = []
    control = AmplifierControl(Pin(log, 'shdn'), Pin(log, 'mute'), 0.0, 0.1, 0.0)
    control.set_playing(True)
    assert wait(lambda: control.unmuted)
    log.clear()
    control.set_playing(False)
    assert wait(lambda: not control.awake)
    assert log[0] == 'mute=0' and log[-1] == 'shdn=0'
    control.close()


def test_close_mutes_before_shutting_down(amp):
    amp.set_playing(True)
    assert wait(lambda: amp.unmuted)
    amp.log.clear()
    amp.close()
    assert amp.log == ['mute=0', 'shdn=0']
    amp.set_playing(True)  # ignored once closed
    assert not amp.awake


def test_settings_reject_the_same_pin_twice():
    with pytest.raises(ValidationError):
        AmplifierSettings(shdn_pin='GPIO17', mute_pin='GPIO17')
    AmplifierSettings(shdn_pin='GPIO17', mute_pin='GPIO27')


def test_plugin_reads_the_play_state_from_status_events():
    plugin = Amplifier()
    seen = []

    class Control:
        def set_playing(self, playing):
            seen.append(playing)

    plugin._control = Control()
    plugin._on_status('player.status', {'state': 'play'})
    plugin._on_status('player.status', {'state': 'pause'})
    plugin._on_status('player.status', None)
    assert seen == [True, False]


def test_a_sound_keeps_the_amplifier_awake_like_playing():
    plugin = Amplifier()
    seen = []

    class Control:
        def set_playing(self, playing):
            seen.append(playing)

    plugin._on_sound('jingle.active', {'active': True})  # before the pins are open: remembered
    plugin._control = Control()
    plugin._apply()
    plugin._on_status('player.status', {'state': 'pause'})
    plugin._on_sound('jingle.active', {'active': False})
    assert seen == [True, True, False]


def test_stop_keeps_the_amplifier_on_for_the_shutdown_sound_then_powers_down(monkeypatch):
    from lauschkiste_plugin_peripherals import amplifier
    monkeypatch.setattr(amplifier, 'SHUTDOWN_SOUND_HOLD', 0.1)
    monkeypatch.setattr(Amplifier, '_shutdown_sound', lambda self: True)
    log = []
    control = AmplifierControl(Pin(log, 'shdn'), Pin(log, 'mute'), 0.0, 0.0, 0.0)
    plugin = Amplifier()
    plugin._control = control
    (thread,) = plugin.stop()
    assert control.awake
    thread.join(2)
    assert not control.awake and not control.unmuted
