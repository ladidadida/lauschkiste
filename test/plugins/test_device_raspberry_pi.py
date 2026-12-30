import subprocess
from unittest.mock import Mock

import pytest

import lauschkiste.common.cfghandler
import lauschkiste_plugin_device_raspberry_pi as device_plugin
from lauschkiste.common.cfghandler import ConfigHandler
from lauschkiste.contract.manager import ModuleManager
from lauschkiste.box.hardware import Hardware
from lauschkiste.common.publishing.bus import EventBus
from lauschkiste_plugin_device_raspberry_pi import bootconfig, pins
from lauschkiste_plugin_device_raspberry_pi.health import parse_throttled


@pytest.fixture(autouse=True)
def clean():
    lauschkiste.common.cfghandler.get_handler('lauschkiste').config_dict({})
    yield
    lauschkiste.common.cfghandler.get_handler('lauschkiste').config_dict({})


def start(settings):
    cfg = ConfigHandler('test')
    cfg.config_dict({'plugins': {'device_raspberry_pi': settings}})
    manager = ModuleManager([Hardware], cfg, EventBus(),
                            plugins={'device_raspberry_pi': lambda: device_plugin.DeviceRaspberryPi}, strict=True)
    manager.load()
    manager.start()
    manager.ready()
    assert manager.failed == {}
    return manager


def test_pin_names():
    assert pins.pin_id(17) == pins.pin_id('17') == pins.pin_id('GPIO17') == pins.pin_id('bcm17') == 'GPIO17'
    assert pins.pin_id('pin11') == 'GPIO17'
    assert pins.pin_id('pin1') is None and pins.pin_id(28) is None and pins.pin_id('x') is None
    header = pins.pins()
    assert len(header) == 40 and header[10]['id'] == 'GPIO17'
    assert 'i2c1.sda' in header[2]['functions'] and header[0]['functions'] == ['power']


def test_device_in_the_hardware_module(monkeypatch):
    popen = Mock()
    monkeypatch.setattr(subprocess, 'Popen', popen)
    manager = start({'sound_card': 'max98357a'})
    hardware = manager.handle('hardware')
    state = hardware.invoke('get_state')
    pins_by_id = {pin.id: pin for pin in state.pins}
    assert state.device == 'raspberry_pi'
    assert [u.purpose for u in pins_by_id['GPIO18'].used_by] == ['sound card max98357a']
    assert hardware.invoke('gpio_line', 'pin11').line == 17
    hardware.invoke('shutdown')
    popen.assert_called_once_with(['sudo', 'shutdown', '-h', 'now'])
    manager.stop()


def test_debug_mode_does_not_shut_down(monkeypatch):
    popen = Mock()
    monkeypatch.setattr(subprocess, 'Popen', popen)
    manager = start({'debug_mode': True})
    manager.handle('hardware').invoke('shutdown')
    manager.handle('hardware').invoke('reboot')
    popen.assert_not_called()
    manager.stop()


def test_parse_throttled():
    state = parse_throttled('throttled=0x50005\n')
    assert state.under_voltage_now and state.throttled_now
    assert state.under_voltage_occurred and state.throttled_occurred
    assert not state.frequency_capped_now


CONFIG = 'dtparam=audio=on\n[all]\n'


def test_boot_config_from_the_settings():
    want = bootconfig.wanted(
        {'plugins': {'device_raspberry_pi': {'sound_card': 'max98357a'},
                     'battery': {'driver': 'max17048'},
                     'power_button': {'preset': 'onoff_shim'}}},
        {'rfid': {'readers': {'read_00': {'module': 'rc522_spi'}}}})
    assert (want.sound_card, want.onboard_audio, want.i2c, want.spi) == ('max98357a', False, True, True)
    assert want.poweroff_line() is None
    assert sorted(bootconfig.pending(CONFIG, want)) == sorted(
        ['sound card max98357a', 'on-chip audio off', 'I²C on', 'SPI on'])
    text = bootconfig.render(CONFIG, want)
    assert 'dtparam=audio=off' in text and 'dtoverlay=max98357a' in text
    assert 'dtparam=i2c_arm=on' in text and 'dtparam=spi=on' in text
    assert bootconfig.pending(text, want) == []
    assert bootconfig.render(text, want) == text


def test_power_off_pin_and_replaced_sound_card():
    want = bootconfig.wanted({'plugins': {'device_raspberry_pi': {'sound_card': 'hifiberry-dac'},
                                          'power_button': {'preset': 'custom', 'poweroff_pin': 'GPIO4'}}})
    text = bootconfig.render('dtoverlay=max98357a\ndtoverlay=gpio-poweroff,gpiopin=26\n', want)
    assert 'max98357a' not in text and text.count('dtoverlay=hifiberry-dac') == 1
    assert 'dtoverlay=gpio-poweroff,gpiopin=4,active_low=1' in text and 'gpiopin=26' not in text


def test_nothing_wanted_changes_nothing():
    want = bootconfig.wanted({'plugins': {'device_raspberry_pi': {}}})
    assert bootconfig.pending(CONFIG, want) == [] and bootconfig.render(CONFIG, want) == CONFIG


def test_detects_raspberry_pi_by_its_model():
    files = {'/proc/device-tree/model': 'Raspberry Pi 3 Model B Rev 1.2\x00'}
    assert device_plugin.DeviceRaspberryPi.detect(files.get) == 'Raspberry Pi 3 Model B Rev 1.2'
    assert device_plugin.DeviceRaspberryPi.detect({}.get) is None


def test_notes_tell_what_is_set_up_and_what_to_check(monkeypatch):
    from lauschkiste_plugin_device_raspberry_pi import hat
    plugin = device_plugin.DeviceRaspberryPi()
    monkeypatch.setattr(plugin, 'boot_pending', lambda: [])
    files = {hat.HAT_DIR + 'vendor': 'HiFiBerry\x00', hat.HAT_DIR + 'product': 'DAC+\x00'}
    handler = lauschkiste.common.cfghandler.get_handler('lauschkiste')

    handler.config_dict({'plugins': {'device_raspberry_pi': {}}})
    (note,) = plugin.notes(files.get)
    assert note['level'] == 'todo' and 'HiFiBerry DAC+' in note['text'] and note['hint'] == 'lauschctl setup hardware'

    handler.config_dict({'plugins': {'device_raspberry_pi': {'sound_card': 'hifiberry-dacplus'}}})
    assert [n['level'] for n in plugin.notes(files.get)] == ['ok']

    handler.config_dict({'plugins': {'device_raspberry_pi': {'sound_card': 'max98357a'}}})
    assert [n['level'] for n in plugin.notes(files.get)] == ['info']

    handler.config_dict({'plugins': {'device_raspberry_pi': {}}})
    assert plugin.notes(lambda path: None) == []

    monkeypatch.setattr(plugin, 'boot_pending', lambda: ['sound card hifiberry-dacplus'])
    (pending,) = plugin.notes(lambda path: None)
    assert pending['level'] == 'todo' and 'reboot' in pending['hint']


def test_the_hardware_state_carries_the_notes(monkeypatch):
    manager = start({})
    hardware = manager.handle('hardware')
    monkeypatch.setattr(device_plugin.RaspberryPiDevice, 'notes',
                        lambda self: [{'id': 'x', 'level': 'todo', 'text': 'Check x', 'hint': 'do y'}])
    state = hardware.invoke('get_state')
    assert [(n.id, n.level, n.hint) for n in state.notes] == [('x', 'todo', 'do y')]
    manager.stop()


def test_signal_preset_has_no_power_off_pin():
    want = bootconfig.wanted({'plugins': {'power_button': {'preset': 'signal', 'poweroff_pin': 'GPIO4'}}})
    assert want.poweroff_line() is None
