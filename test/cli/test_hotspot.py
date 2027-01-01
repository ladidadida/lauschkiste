import importlib.util
import subprocess

import pytest

import lauschkiste.common.paths

spec = importlib.util.spec_from_file_location(
    'hotspot_program', str(lauschkiste.common.paths.resource('hotspot', 'hotspot.py')))
program = importlib.util.module_from_spec(spec)
spec.loader.exec_module(program)

PROFILE = 'Box'


class Machine:
    """A fake NetworkManager with one WiFi adapter."""

    def __init__(self):
        self.now = 1000.0
        self.commands = []
        self.connection = ''
        self.state = 'disconnected'
        self.wired = False
        self.clients = 0
        self.saved = {'u-home': ('Zu Hause', 'no', 0)}
        self.near = set()
        self.wrong_password = set()
        self.scans_as_access_point = True
        self.second_interface = False

    def clock(self):
        return self.now

    def __call__(self, command, **kwargs):
        self.commands.append(command)
        output = self.answer(command)
        return subprocess.CompletedProcess(command, 0 if output is not None else 1, output or '', '')

    def answer(self, command):
        if command[0] == 'iw':
            if 'station' in command:
                return 'Station aa:bb (on wlan0)\n\tinactive time: 1 ms\n' * self.clients
            if not self.scans_as_access_point:
                return None
            return ''.join(f'BSS 00:11(on wlan0)\n\tSSID: {name}\n' for name in self.near)
        args = [a for a in command[1:] if a != '-t']
        if args[-1] == 'device':
            cable = 'connected' if self.wired else 'unavailable'
            second = 'join0:wifi:connecting:\n' if self.second_interface else ''
            return f'eth0:ethernet:{cable}:\nwlan0:wifi:{self.state}:{self.connection}\n{second}'
        if args[-2:] == ['connection', 'show']:
            return 'u-box:802-11-wireless:no:0\n' + ''.join(
                f'{uuid}:802-11-wireless:yes:{priority}\n' for uuid, (_, _, priority) in self.saved.items())
        if 'show' in args:
            name, hidden, _ = self.saved[args[-1]]
            name = name.replace(':', '\\:')
            return (f'802-11-wireless.ssid:{name}\n802-11-wireless.mode:infrastructure\n'
                    f'802-11-wireless.hidden:{hidden}\n')
        if 'list' in args:
            return ''.join(name.replace(':', '\\:') + '\n' for name in self.near)
        if 'down' in args:
            self.state, self.connection = 'disconnected', ''
            return ''
        if args[:3] == ['connection', 'up', 'id']:
            self.state, self.connection = 'connected', args[-1]
            return ''
        if args[:3] == ['connection', 'up', 'uuid']:
            name = self.saved[args[-1]][0]
            if name not in self.near or args[-1] in self.wrong_password:
                self.state, self.connection = 'disconnected', ''
                return None
            self.state, self.connection = 'connected', name
            return ''
        raise AssertionError(command)


@pytest.fixture
def box(tmp_path):
    machine = Machine()
    machine.hotspot = program.Hotspot(PROFILE, 'wlan0', run=machine, clock=machine.clock,
                                      keep_open=tmp_path / 'keep-open')

    def wait(seconds):
        for _ in range(0, seconds, program.POLL):
            machine.now += program.POLL
            machine.hotspot.tick()

    machine.wait = wait
    return machine


def test_the_hotspot_opens_only_after_a_while_without_a_network(box):
    box.wait(program.GRACE)
    assert box.connection == ''
    box.wait(program.POLL)
    assert box.connection == PROFILE


@pytest.mark.parametrize('state', ['unavailable', 'unmanaged', 'connecting (getting IP configuration)'])
def test_it_stays_closed_while_the_wifi_is_off_not_managed_or_connecting(box, state):
    box.state = state
    box.wait(600)
    assert box.connection == ''


def test_it_stays_closed_while_a_cable_is_connected(box):
    box.wired = True
    box.wait(600)
    assert box.connection == ''


def test_a_network_that_comes_back_replaces_the_hotspot(box):
    box.wait(120)
    box.wait(600)
    assert box.connection == PROFILE
    box.near = {'Zu Hause'}
    box.wait(program.LOOK + program.POLL)
    assert box.connection == 'Zu Hause'


def test_nobody_is_thrown_off_the_hotspot(box):
    box.wait(120)
    box.near, box.clients = {'Zu Hause'}, 1
    box.wait(1200)
    assert box.connection == PROFILE
    assert not any('scan' in command for command in box.commands)
    box.clients = 0
    box.wait(program.LOOK)
    assert box.connection == 'Zu Hause'


def test_it_keeps_out_while_a_network_is_joined_on_a_second_interface(box, monkeypatch):
    monkeypatch.setattr(program, 'radio', lambda device: 'phy0')
    box.wait(120)
    box.near, box.second_interface = {'Zu Hause'}, True
    box.wait(1200)
    assert box.connection == PROFILE
    box.second_interface = False
    box.wait(program.LOOK)
    assert box.connection == 'Zu Hause'


def test_the_hotspot_is_not_closed_when_no_known_network_is_near(box):
    box.wait(120)
    box.near = {'Nachbar'}
    box.wait(1200)
    assert not any('down' in command for command in box.commands)


def test_a_network_that_refuses_the_password_is_tried_again_only_later(box):
    box.wait(120)
    box.near, box.wrong_password = {'Zu Hause'}, {'u-home'}
    box.wait(program.LOOK + program.POLL)
    assert box.connection == PROFILE
    tries = len([c for c in box.commands if 'uuid' in c and 'up' in c])
    box.wait(program.RETRY - program.LOOK)
    assert len([c for c in box.commands if 'uuid' in c and 'up' in c]) == tries == 1
    box.wrong_password = set()
    box.wait(program.LOOK * 2)
    assert box.connection == 'Zu Hause'


def test_the_preferred_network_is_tried_first(box):
    box.saved = {'u-home': ('Zu Hause', 'no', 0), 'u-oma': ('Oma: Garten', 'no', 5)}
    box.wait(120)
    box.near = {'Zu Hause', 'Oma: Garten'}
    box.wait(program.LOOK + program.POLL)
    assert [c[-1] for c in box.commands if 'up' in c and 'uuid' in c] == ['u-oma']


def test_a_hidden_network_is_tried_without_being_seen(box):
    box.saved = {'u-home': ('Zu Hause', 'yes', 0)}
    box.wait(120)
    box.wait(program.LOOK)
    assert ['nmcli', 'connection', 'up', 'uuid', 'u-home'] in box.commands
    assert box.connection == PROFILE


def test_an_adapter_that_cannot_search_as_access_point_closes_the_hotspot_for_it_but_rarely(box):
    box.scans_as_access_point = False
    box.wait(120)
    box.wait(program.LOOK)
    assert box.connection == PROFILE
    closed = len([c for c in box.commands if 'down' in c])
    box.wait(program.RETRY - program.LOOK)
    assert len([c for c in box.commands if 'down' in c]) == closed == 1
    box.near = {'Zu Hause'}
    box.wait(program.LOOK * 2)
    assert box.connection == 'Zu Hause'


def test_opened_by_hand_it_stays_open_until_a_network_was_joined(box):
    box.near = {'Zu Hause'}
    box.hotspot.keep_open.touch()
    box.hotspot.open()
    box.wait(1200)
    assert box.connection == PROFILE
    box.connection = 'Zu Hause'
    box.wait(program.POLL)
    assert not box.hotspot.keep_open.exists()


def test_names_with_special_characters_are_read():
    assert program.split_terse('wlan0:wifi:connected:Oma\\: Garten') == ['wlan0', 'wifi', 'connected', 'Oma: Garten']
    assert program.split_terse('a::c\\\\') == ['a', '', 'c\\']
    assert program.scanned_ssids('\tSSID: Caf\\xc3\\xa9\n\tSSID: \n\tSSID: FRITZ!Box 7490\n') == {'Café', 'FRITZ!Box 7490'}


@pytest.mark.parametrize('driver, ciphers, faulty', [
    ('brcmfmac', 'CCMP-128 (00-0f-ac:4)', True),
    ('brcmfmac', 'CCMP-128 (00-0f-ac:4)\n* CMAC (00-0f-ac:6)', False),
    ('brcmfmac', None, False),
    ('ath9k', 'CCMP-128 (00-0f-ac:4)', False)])
def test_a_firmware_no_device_can_log_in_with_is_recognized(monkeypatch, capsys, driver, ciphers, faulty):
    links = {'/sys/class/net/wlan0/device/driver': f'/sys/bus/sdio/drivers/{driver}',
             '/sys/class/net/wlan0/phy80211': '/sys/class/ieee80211/phy0'}
    monkeypatch.setattr(program.os.path, 'realpath', links.__getitem__)

    def run(command, **kwargs):
        assert command == ['iw', 'phy', 'phy0', 'info']
        return subprocess.CompletedProcess(command, 1 if ciphers is None else 0, ciphers or '', '')

    assert bool(program.login_problem('wlan0', run)) == faulty
    monkeypatch.setattr(program.subprocess, 'run', run)
    monkeypatch.setattr(program.login_problem, '__defaults__', (run,))
    assert program.main(['check']) == 0
    assert capsys.readouterr().out.startswith('faulty: ' if faulty else 'ok')
