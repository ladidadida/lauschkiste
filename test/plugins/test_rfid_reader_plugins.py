import importlib.util
import sys
from unittest.mock import Mock

import pytest

pytest.importorskip('lauschkiste_plugin_rfid_readers', reason="the rfid-readers plugin package is not installed")

import lauschkiste.common.config
import lauschkiste_plugin_rfid_readers
from lauschkiste.modules.hardware.module import Hardware
from lauschkiste.common.config import ConfigHandler
from lauschkiste.framework.manager import ModuleManager, discover_plugins
from lauschkiste.common.publishing.bus import EventBus
from lauschkiste.modules.cards.module import Cards
from lauschkiste.modules.rfid.module import Rfid


@pytest.fixture
def start(tmp_path):
    main = lauschkiste.common.config.get_handler('lauschkiste')
    main.config_dict({})
    (tmp_path / 'rfid.yaml').write_text("rfid:\n  readers: {}\n")
    managers = []

    def _start(enabled):
        cfg = ConfigHandler('test')
        cfg.config_dict({
            'plugins': {name: {} for name in enabled},
            'cards': {'database': str(tmp_path / 'cards.yaml')},
            'rfid': {'reader_config': str(tmp_path / 'rfid.yaml')},
        })
        manager = ModuleManager([Hardware, Cards, Rfid], cfg, EventBus(), plugins=discover_plugins(), strict=True)
        manager.load()
        manager.start()
        manager.ready()
        managers.append(manager)
        return manager

    yield _start
    for manager in managers:
        manager.stop()
    main.config_dict({})


def test_every_bundled_driver_is_an_installed_plugin():
    installed = discover_plugins()
    for name in ('generic_usb', 'rdm6300_serial', 'rc522_spi', 'mfrc522_i2c',
                 'pn532_i2c_py532', 'generic_nfcpy'):
        assert f'rfid_{name}' in installed


def test_enabled_driver_plugin_registers_its_driver(start):
    manager = start(['rfid_generic_usb'])
    assert manager.failed == {}
    readers = manager.instance('rfid').readers
    assert readers.names() == ['generic_usb']
    assert isinstance(readers.get('generic_usb'), lauschkiste_plugin_rfid_readers.ReaderDriver)


def test_only_enabled_drivers_are_registered(start):
    manager = start([])
    assert manager.instance('rfid').readers.names() == []


@pytest.mark.skipif(importlib.util.find_spec('nfc') is not None, reason="nfcpy is installed")
def test_driver_with_missing_dependency_is_skipped(start):
    manager = start(['rfid_generic_usb', 'rfid_generic_nfcpy'])
    assert 'nfc' in manager.failed['rfid_generic_nfcpy']
    assert manager.instance('rfid').readers.names() == ['generic_usb']


@pytest.mark.parametrize('given, bus, ce', [({}, 0, 0), ({'spi_bus': None, 'spi_ce': None}, 0, 0),
                                            ({'spi_bus': 1, 'spi_ce': 1}, 1, 1)])
def test_rc522_uses_the_usual_wiring_when_the_settings_name_none(monkeypatch, given, bus, ce):
    monkeypatch.setitem(sys.modules, 'spidev', Mock())
    from lauschkiste_plugin_rfid_readers.rc522_spi import rc522_spi
    config = {'pin_irq': 24, **given}
    monkeypatch.setattr(rc522_spi.pirc522, 'RFID', Mock())
    readers = lauschkiste.common.config.get_handler('rfid')
    readers.config_dict({'rfid': {'readers': {'one': {'config': config}}}})
    try:
        assert rc522_spi.claims(config)[0]['resource'] == f'spi{bus}'
        rc522_spi.ReaderClass('one')
        used = rc522_spi.pirc522.RFID.call_args.kwargs
        assert (used['bus'], used['device']) == (bus, ce)
    finally:
        readers.config_dict({})
