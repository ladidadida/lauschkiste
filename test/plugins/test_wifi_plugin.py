import os
import subprocess
import time

import pytest

import lauschkiste_plugin_wifi as wifi
from lauschkiste.plugin_api import OperationError

DEVICES = 'wlan0:wifi:connected\ntailscale0:tun:connected (externally)\np2p-dev-wlan0:wifi-p2p:disconnected\n'
HOME, TUNNEL, HOTSPOT = (f'0000000{n}-0000-0000-0000-000000000000' for n in (1, 2, 3))
CONNECTIONS = (f'preconfigured:{HOME}:802-11-wireless:yes:0:yes\ntailscale0:{TUNNEL}:tun:no:0:yes\n'
               f'phoniebox-hotspot:{HOTSPOT}:802-11-wireless:yes:-100:no\n')
DETAILS = {
    HOME: '802-11-wireless.ssid:FRITZ!Box 7490\n802-11-wireless.mode:infrastructure\nipv4.addresses:\n',
    HOTSPOT: '802-11-wireless.ssid:Phoniebox\n802-11-wireless.mode:ap\nipv4.addresses:10.42.0.1/24\n',
}
SCAN = (' :Betreuungsbuero:64:WPA2 WPA3\n :Betreuungsbuero:60:WPA2\n*:FRITZ!Box 7490:50:WPA2\n'
        ' :Cafe\\: Free:30:\n ::20:WPA2\n')


class Nmcli:
    """A fake NetworkManager: answers by the arguments it is called with."""

    def __init__(self):
        self.calls = []
        self.hotspot_active = False
        self.denied = False
        self.fail = None
        self.added_profiles = {}
        self.dropped = False

    def __call__(self, command, **kwargs):
        if 'sh' in command:  # reads the password from stdin and passes it on
            start = command.index('sh')
            assert command[start:start + 4] == ['sh', '-c', wifi.WITH_PASSWORD, 'sh']
            password = kwargs['input'].rstrip('\n')
            assert password not in command
            command = [*command[:start], 'nmcli', *command[start + 4:], 'wifi-sec.psk', password]
        sudo = command[:2] == ['sudo', '-n']
        args = command[3:] if sudo else command[1:]
        if command[0] == 'systemctl':
            return subprocess.CompletedProcess(command, 0, 'enabled\n', '')
        self.calls.append((sudo, args))
        if self.denied and not sudo and 'delete' in args:
            return subprocess.CompletedProcess(command, 1, '', 'Error: Not authorized to control networking.')
        if args[:2] == ['connection', 'down']:
            self.hotspot_active = False
        if args[:2] == ['connection', 'delete']:
            self.added_profiles.pop(args[-1], None)
            return subprocess.CompletedProcess(command, 0, '', '')
        if args == ['connection', 'up', 'uuid', HOTSPOT]:
            self.hotspot_active = True
        elif self.fail and ('connect' in args or 'up' in args):
            return subprocess.CompletedProcess(command, 4, '', self.fail)
        if args[:3] == ['connection', 'add', 'type']:
            uuid = f'{len(self.calls):08x}-0000-0000-0000-000000000000'
            self.added_profiles[uuid] = args[args.index('ssid') + 1]
            return subprocess.CompletedProcess(command, 0, f"Connection 'x' ({uuid}) successfully added.\n", '')
        return subprocess.CompletedProcess(command, 0, self.answer(args), '')

    def answer(self, args):
        if args[:3] == ['-t', '-f', 'DEVICE,TYPE,STATE']:
            return DEVICES
        if 'IP4.ADDRESS' in args:
            return 'IP4.ADDRESS[1]:' + ('10.42.0.1/24' if self.hotspot_active else '192.168.0.82/24') + '\n'
        if args[-3:-1] == ['connection', 'show'] or args[:1] == ['-t'] and 'NAME,UUID' in args[2]:
            connections = CONNECTIONS.replace('no\n', 'yes\n') if self.hotspot_active else CONNECTIONS
            if self.dropped:
                connections = connections.replace('yes:0:yes', 'yes:0:no')
            return connections + ''.join(
                f'{ssid}:{uuid}:802-11-wireless:yes:0:no\n' for uuid, ssid in self.added_profiles.items())
        if args[-2] == 'uuid' and args[-1] in self.added_profiles:
            return (f'802-11-wireless.ssid:{self.added_profiles[args[-1]]}\n'
                    '802-11-wireless.mode:infrastructure\nipv4.addresses:\n')
        if args[-3:-1] == ['connection', 'show'] or args[-2] == 'uuid':
            return DETAILS[args[-1]]
        if args[:2] == ['device', 'wifi'] and args[2] == 'list' or 'IN-USE,SSID,SIGNAL,SECURITY' in args:
            return SCAN
        if args == ['radio', 'wifi']:
            return 'enabled\n'
        return ''


@pytest.fixture
def plugin(monkeypatch):
    monkeypatch.setattr(wifi.Wifi, 'installed', staticmethod(lambda: True))
    monkeypatch.setattr(wifi, 'ANSWER_DELAY', 0)
    monkeypatch.setattr(wifi, 'LIST_DELAY', 0)
    instance = wifi.Wifi()
    instance._run = Nmcli()
    return instance


def test_terse_output_is_split_at_unescaped_colons_only():
    assert wifi.split_terse('*:Cafe\\: Free:30:WPA2') == ['*', 'Cafe: Free', '30', 'WPA2']
    assert wifi.split_terse('a\\\\b:c') == ['a\\b', 'c']


def test_status_shows_the_connection_and_the_configured_hotspot(plugin):
    status = plugin.get_status()
    assert (status.available, status.device, status.enabled, status.connected) == (True, 'wlan0', True, True)
    assert (status.ssid, status.signal, status.address) == ('FRITZ!Box 7490', 50, '192.168.0.82')
    assert status.hotspot.configured and not status.hotspot.active
    assert (status.hotspot.ssid, status.hotspot.address, status.hotspot.automatic) == ('Phoniebox', '10.42.0.1', True)


def test_status_while_the_hotspot_is_open_is_not_a_connection_to_a_network(plugin):
    plugin._run.hotspot_active = True
    status = plugin.get_status()
    assert status.hotspot.active and status.hotspot.address == '10.42.0.1'
    assert not status.connected and status.ssid is None


def test_status_names_the_address_on_a_network_cable(plugin):
    assert plugin.get_status().cable is None
    answer = plugin._run

    def wired(command, **kwargs):
        if command[-1] == 'eth0':
            return subprocess.CompletedProcess(command, 0, 'IP4.ADDRESS[1]:192.168.0.99/24\n', '')
        result = answer(command, **kwargs)
        if command[-1] == 'device':
            result.stdout += 'eth0:ethernet:connected\n'
        return result

    plugin._run = wired
    status = plugin.get_status()
    assert (status.cable, status.address, status.connected) == ('192.168.0.99', '192.168.0.82', True)


def test_status_without_networkmanager_or_wifi_device(monkeypatch, plugin):
    monkeypatch.setattr(wifi.Wifi, 'installed', staticmethod(lambda: False))
    assert plugin.get_status().available is False
    assert plugin.get_networks() == [] and plugin.scan() == []


def test_saved_networks_mark_the_hotspot_and_whether_they_are_in_range(plugin):
    networks = {n.name: n for n in plugin.get_networks()}
    assert set(networks) == {'preconfigured', 'phoniebox-hotspot'}
    assert networks['preconfigured'].active and networks['preconfigured'].in_range
    assert networks['phoniebox-hotspot'].hotspot and networks['phoniebox-hotspot'].priority == -100
    assert not networks['phoniebox-hotspot'].in_range


def test_scan_lists_each_network_once_strongest_first_and_marks_known_ones(plugin):
    found = plugin.scan()
    assert [n.ssid for n in found] == ['FRITZ!Box 7490', 'Betreuungsbuero', 'Cafe: Free']
    by_ssid = {n.ssid: n for n in found}
    assert by_ssid['Betreuungsbuero'].signal == 64 and by_ssid['Cafe: Free'].security == ''
    assert by_ssid['FRITZ!Box 7490'].known and by_ssid['FRITZ!Box 7490'].in_use and not by_ssid['Betreuungsbuero'].known


def test_connecting_to_a_new_network_passes_the_password_and_hides_it_in_errors(plugin):
    plugin.connect('Bodensee', 'geheim1234')
    added = next(args for _, args in plugin._run.calls if args[:2] == ['connection', 'add'])
    assert added[-4:] == ['wifi-sec.key-mgmt', 'wpa-psk', 'wifi-sec.psk', 'geheim1234']
    assert any(args[:3] == ['connection', 'up', 'uuid'] for _, args in plugin._run.calls)
    plugin._run.fail = 'Error: Connection activation failed: secret geheim1234 rejected'
    with pytest.raises(OperationError) as error:
        plugin.connect('Bodensee', 'geheim1234')
    assert 'geheim1234' not in error.value.message and error.value.code == 'wifi_failed'


def test_the_password_reaches_nmcli_unchanged_and_is_not_on_the_command_line(plugin, monkeypatch, tmp_path):
    fake = tmp_path / 'nmcli'
    fake.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
    fake.chmod(0o755)
    monkeypatch.setenv('PATH', f"{tmp_path}:{os.environ['PATH']}")
    commands = []

    def run(command, **kwargs):
        commands.append(command)
        return subprocess.run(command, **kwargs)

    plugin._run = run
    password = ' a$b`c"d\'e\\n %s '
    assert plugin._nmcli('connection', 'add', secret=password, set_password=True).splitlines() == [
        'connection', 'add', 'wifi-sec.psk', password]
    assert not any(password in part for command in commands for part in command)


def test_a_new_network_connects_by_itself_only_after_it_was_joined(plugin):
    plugin.connect('Bodensee', 'geheim1234')
    commands = [args for _, args in plugin._run.calls]
    added = next(args for args in commands if args[:2] == ['connection', 'add'])
    assert added[added.index('connection.autoconnect') + 1] == 'no'
    enabled = next(args for args in commands if args[-2:] == ['connection.autoconnect', 'yes'])
    assert commands.index(enabled) > next(n for n, args in enumerate(commands) if args[:2] == ['connection', 'up'])


def test_going_back_is_tried_again_while_networkmanager_is_busy(plugin, monkeypatch):
    monkeypatch.setattr(wifi, 'RECOVER_PAUSE', 0)
    fake, busy = plugin._run, [1, 2, 3]
    fake.added_profiles['failed'] = 'Bodensee'

    def run(command, **kwargs):
        if busy:
            busy.pop()
            raise subprocess.TimeoutExpired(command, 15)
        return fake(command, **kwargs)

    plugin._run = run
    plugin._recover({HOME, HOTSPOT}, {'uuid': HOTSPOT, 'name': 'phoniebox-hotspot'})
    commands = [args for _, args in fake.calls]
    assert ['connection', 'delete', 'uuid', 'failed'] in commands
    assert ['connection', 'up', 'uuid', HOTSPOT] in commands


def test_the_hotspot_comes_back_even_if_the_failed_network_cannot_be_deleted(plugin, monkeypatch):
    monkeypatch.setattr(wifi, 'RECOVER_PAUSE', 0)
    fake = plugin._run
    fake.added_profiles['failed'] = 'Bodensee'

    def run(command, **kwargs):
        if 'delete' in command:
            raise subprocess.TimeoutExpired(command, 15)
        return fake(command, **kwargs)

    plugin._run = run
    plugin._recover({HOME, HOTSPOT}, {'uuid': HOTSPOT, 'name': 'phoniebox-hotspot'})
    assert ['connection', 'up', 'uuid', HOTSPOT] in [args for _, args in fake.calls]


def test_saving_an_unavailable_network_creates_an_autoconnect_profile_without_connecting(plugin):
    networks = plugin.save_network(' Bodensee ', 'geheim1234', hidden=True)
    saved = next(args for _, args in plugin._run.calls if args[:3] == ['connection', 'add', 'type'])
    assert saved == [
        'connection', 'add', 'type', 'wifi', 'ifname', 'wlan0', 'con-name', 'Bodensee', 'ssid', 'Bodensee',
        'connection.autoconnect', 'yes', '802-11-wireless.hidden', 'yes',
        'wifi-sec.key-mgmt', 'wpa-psk', 'wifi-sec.psk', 'geheim1234',
    ]
    assert not any(args[:2] == ['connection', 'up'] for _, args in plugin._run.calls)
    assert any(network.ssid == 'Bodensee' and network.autoconnect for network in networks)


def test_saving_an_open_network_does_not_add_wifi_security_settings(plugin):
    plugin.save_network('Cafe')
    saved = next(args for _, args in plugin._run.calls if args[:3] == ['connection', 'add', 'type'])
    assert 'wifi-sec.key-mgmt' not in saved and 'wifi-sec.psk' not in saved


def test_saving_a_network_that_is_already_saved_is_refused(plugin):
    with pytest.raises(OperationError) as error:
        plugin.save_network('FRITZ!Box 7490')
    assert error.value.code == 'wifi_network_exists'
    assert not any(args[:3] == ['connection', 'add', 'type'] for _, args in plugin._run.calls)


def test_a_saved_network_is_joined_again_without_a_password(plugin):
    plugin.connect('FRITZ!Box 7490')
    assert (False, ['connection', 'up', 'uuid', HOME]) in plugin._run.calls


@pytest.mark.parametrize('ssid,password', [('', None), ('x' * 33, None), ('Bodensee', 'short')])
def test_invalid_input_is_refused_before_nmcli_is_called(plugin, ssid, password):
    with pytest.raises(OperationError) as error:
        plugin.connect(ssid, password)
    assert error.value.status == 422 and plugin._run.calls == []


def test_forgetting_deletes_a_network_but_not_the_hotspot(plugin):
    plugin._run.dropped = True  # not in use
    plugin.forget('preconfigured')
    assert (False, ['connection', 'delete', 'uuid', HOME]) in plugin._run.calls
    with pytest.raises(OperationError) as error:
        plugin.forget('phoniebox-hotspot')
    assert error.value.code == 'hotspot'
    with pytest.raises(OperationError) as error:
        plugin.forget('nope')
    assert error.value.status == 404


def test_a_change_that_is_not_allowed_is_tried_again_through_sudo(plugin):
    plugin._run.denied = True
    plugin._run.dropped = True
    plugin.forget('preconfigured')
    assert (True, ['connection', 'delete', 'uuid', HOME]) in plugin._run.calls


def test_the_network_in_use_is_deleted_after_the_answer(plugin, monkeypatch):
    monkeypatch.setattr(wifi, 'ANSWER_DELAY', 0.1)
    delete = ['connection', 'delete', 'uuid', HOME]
    assert 'preconfigured' not in [n.name for n in plugin.forget('preconfigured')]
    assert delete not in [args for _, args in plugin._run.calls]
    plugin._thread.join(2)
    assert delete in [args for _, args in plugin._run.calls]


@pytest.mark.parametrize('answer, faulty', [('faulty: too old\n', True), ('ok\n', False), (None, False)])
def test_a_hotspot_nobody_can_log_in_to_is_reported(plugin, answer, faulty):
    fake, checks = plugin._run, []

    def run(command, **kwargs):
        if command[0] == wifi.HOTSPOT_PROGRAM:
            checks.append(command)
            if answer is None:
                raise FileNotFoundError(command[0])
            return subprocess.CompletedProcess(command, 0, answer, '')
        return fake(command, **kwargs)

    plugin._run = run
    assert plugin.get_status().hotspot_faulty is faulty
    plugin.get_status()
    assert len(checks) == 1


def wait_to_leave(plugin):
    for _ in range(200):
        if plugin._leaving:
            return plugin._leaving
        time.sleep(0.01)
    raise AssertionError('the hotspot does not wait to be closed')


def switch(plugin, leave=True):
    wait_to_leave(plugin)
    plugin.leave_hotspot(leave)
    plugin._thread.join(2)
    assert not plugin._thread.is_alive() and plugin._leaving is None


def test_from_the_hotspot_it_is_closed_first_then_the_network_is_joined(plugin):
    plugin._run.hotspot_active = True
    status = plugin.connect('Bodensee', 'geheim1234')
    assert status.attempt.state == 'connecting' and status.attempt.ssid == 'Bodensee'
    assert wait_to_leave(plugin).address is None and plugin._run.hotspot_active
    switch(plugin)
    assert plugin._attempt.state == 'connected'
    commands = [args for _, args in plugin._run.calls if args[:1] in (['connection'], ['device'])]
    down = commands.index(['connection', 'down', 'uuid', HOTSPOT])
    join = next(n for n, args in enumerate(commands) if args[:2] == ['connection', 'up'])
    assert down < join
    assert ['connection', 'up', 'uuid', HOTSPOT] not in commands


def test_a_failed_switch_opens_the_hotspot_again_and_keeps_the_reason(plugin):
    plugin._run.hotspot_active = True
    plugin._run.fail = 'Error: Connection activation failed: Secrets were required, but not provided'
    plugin.connect('Bodensee', 'geheim1234')
    switch(plugin)
    assert plugin._attempt.state == 'failed' and plugin._attempt.code == 'wifi_password'
    assert (False, ['connection', 'up', 'uuid', HOTSPOT]) in plugin._run.calls
    assert plugin.get_status().attempt.state == 'failed'


def test_a_failed_try_at_home_leaves_no_network_behind_and_keeps_the_connection(plugin):
    plugin._run.fail = 'Error: Secrets were required, but not provided\nHint: use journalctl'
    with pytest.raises(OperationError) as error:
        plugin.connect('Bodensee', 'falsch1234')
    assert error.value.code == 'wifi_password'
    assert plugin._run.added_profiles == {}
    commands = [args for _, args in plugin._run.calls]
    assert len([args for args in commands if args[:2] == ['connection', 'up']]) == 1
    assert ['connection', 'delete', 'uuid', HOME] not in commands


def test_a_new_password_replaces_the_saved_network_only_when_it_works(plugin):
    plugin._run.fail = 'Error: Secrets were required, but not provided'
    with pytest.raises(OperationError):
        plugin.connect('FRITZ!Box 7490', 'falsch1234')
    assert (False, ['connection', 'delete', 'uuid', HOME]) not in plugin._run.calls
    plugin._run.fail = None
    plugin.connect('FRITZ!Box 7490', 'richtig1234')
    assert (False, ['connection', 'delete', 'uuid', HOME]) in plugin._run.calls
    assert list(plugin._run.added_profiles.values()) == ['FRITZ!Box 7490']


def test_a_failed_try_at_home_goes_back_to_the_network_used_before(plugin):
    profiles = plugin._profiles()
    plugin._run.dropped = True
    plugin._recover({p['uuid'] for p in profiles}, profiles[0])
    assert (False, ['connection', 'up', 'uuid', HOME]) in plugin._run.calls


def test_a_network_that_is_deleted_during_the_status_request_is_left_out(plugin):
    answer = plugin._run

    def gone(command, **kwargs):
        if command[-1] == HOTSPOT:
            return subprocess.CompletedProcess(command, 10, '', 'Error: no such connection profile.')
        return answer(command, **kwargs)

    plugin._run = gone
    assert plugin.get_status().connected
    assert [n.name for n in plugin.get_networks()] == ['preconfigured']


def test_a_failed_switch_is_reported_only_when_the_hotspot_is_open_again(plugin):
    plugin._run.hotspot_active = True
    plugin._run.fail = 'Error: Secrets were required, but not provided'
    states = []
    recover = plugin._recover
    plugin._recover = lambda *args: (states.append(plugin._attempt.state), recover(*args))
    plugin.connect('Bodensee', 'geheim1234')
    switch(plugin)
    assert states == ['connecting'] and plugin._attempt.state == 'failed'


def test_a_second_switch_is_refused_while_one_runs(plugin):
    import threading
    release = threading.Event()
    plugin._thread = threading.Thread(target=release.wait)
    plugin._thread.start()
    try:
        with pytest.raises(OperationError) as error:
            plugin.connect('Bodensee', 'geheim1234')
        assert error.value.code == 'wifi_busy'
    finally:
        release.set()


@pytest.mark.parametrize('able', [True, False])
def test_a_scan_from_the_open_hotspot_leaves_out_the_hotspot(plugin, monkeypatch, able):
    monkeypatch.setattr(wifi, 'LIST_DELAY', 0)
    monkeypatch.setattr(wifi.time, 'sleep', lambda _: None)
    fake = plugin._run
    fake.hotspot_active = True
    searches = []

    def run(command, **kwargs):
        if 'iw' in command:
            searches.append(command)
            return subprocess.CompletedProcess(command, 0 if able else 240, '', '')
        result = fake(command, **kwargs)
        if 'IN-USE,SSID,SIGNAL,SECURITY' in command:
            result.stdout = '*:Phoniebox:0:WPA2\n' + (' :Betreuungsbuero:64:WPA2\n' if able else '')
        return result

    plugin._run = run
    assert [n.ssid for n in plugin.scan(rescan=True)] == (['Betreuungsbuero'] if able else [])
    assert searches == [['sudo', '-n', 'iw', 'dev', 'wlan0', 'scan', 'ap-force']]
    scans = [args for _, args in fake.calls if 'IN-USE,SSID,SIGNAL,SECURITY' in args]
    assert scans and all(args[args.index('--rescan') + 1] == 'no' for args in scans)


class TwoInterfaces(Nmcli):
    """An adapter that can join a network while its hotspot is open."""

    def __init__(self, seen='Bodensee:AA\\:BB\\:CC\\:DD\\:EE\\:02:6:70\nBodensee:AA\\:BB\\:CC\\:DD\\:EE\\:01:44:90\n'):
        super().__init__()
        self.hotspot_active = True
        self.seen = seen
        self.second = False
        self.refuse = None
        self.roots = []
        self.copy = None
        self.saved = True

    def __call__(self, command, **kwargs):
        args = command[2:] if command[:2] == ['sudo', '-n'] else command
        if args[0] in ('iw', 'ip'):
            self.roots.append(args)
            if args[0] == 'ip':
                return subprocess.CompletedProcess(
                    command, 0, '[{"address": "ba:27:eb:00:00:01", "permaddr": "b8:27:eb:00:00:01"}]', '')
            if 'add' in args:
                self.second = True
            ok = self.second
            if 'del' in args:
                self.second = False
            return subprocess.CompletedProcess(command, 0 if ok else 237, '', '')
        if args[0] == 'grep':
            return subprocess.CompletedProcess(
                command, 0 if self.saved else 1, 'shadowed-storage=/etc/h.nmconnection\n' if self.saved else '', '')
        if args[0] == 'rm':
            assert args[-1] == self.copy
            self.copy = None
            return subprocess.CompletedProcess(command, 0, '', '')
        if 'UUID,FILENAME' in args:
            path = self.copy or '/etc/NetworkManager/system-connections/h.nmconnection'
            return subprocess.CompletedProcess(command, 0, f'{HOTSPOT}:{path}\n', '')
        if args[1:5] == ['connection', 'modify', '--temporary', 'uuid']:
            self.copy = '/run/NetworkManager/system-connections/h.nmconnection'
        if 'SSID,BSSID,CHAN,SIGNAL' in args:
            return subprocess.CompletedProcess(command, 0, self.seen, '')
        if args[-1] == wifi.TRIAL_PROFILE and 'up' in args and self.refuse:
            self.calls.append((True, args[1:]))
            return subprocess.CompletedProcess(command, 4, '', self.refuse)
        if args[-1] == wifi.TRIAL_DEVICE and 'IP4.ADDRESS' in args:
            return subprocess.CompletedProcess(command, 0, 'IP4.ADDRESS[1]:192.168.0.82/24\n', '')
        return super().__call__(command, **kwargs)

    def commands(self):
        return [args for _, args in self.calls if args[:1] == ['connection']]


@pytest.fixture
def beside(plugin):
    plugin._run = TwoInterfaces()
    return plugin


def test_a_hotspot_that_waits_for_nothing_cannot_be_left(plugin):
    with pytest.raises(OperationError) as error:
        plugin.leave_hotspot()
    assert error.value.code == 'not_leaving'


def test_a_try_without_the_hotspot_can_be_read_from_the_status(plugin):
    assert plugin.connect('Bodensee', 'geheim1234').attempt.state == 'connected'
    plugin._run.fail = 'Error: Secrets were required, but not provided'
    with pytest.raises(OperationError):
        plugin.connect('Bodensee', 'falsch1234')
    attempt = plugin.get_status().attempt
    assert (attempt.ssid, attempt.state, attempt.code) == ('Bodensee', 'failed', 'wifi_password')


def test_the_hotspot_stays_open_until_it_is_left(beside, monkeypatch):
    monkeypatch.setattr(wifi, 'LEAVING_POLL', 0.01)
    beside.connect('Bodensee', 'geheim1234')
    wait_to_leave(beside)
    time.sleep(0.1)
    leaving = beside.get_status().leaving
    assert (leaving.ssid, leaving.address) == ('Bodensee', '192.168.0.82')
    assert beside._run.hotspot_active and beside._run.second and beside._attempt.state == 'connecting'
    switch(beside)
    assert not beside._run.hotspot_active and not beside._run.second
    assert beside._attempt.state == 'connected'
    commands = beside._run.commands()
    trial = next(args for args in commands if args[:4] == ['connection', 'modify', '--temporary', 'id'])
    assert 'AA:BB:CC:DD:EE:02' in trial and 'b8:27:eb:00:00:01' in trial  # in the hotspot's band, not the strongest
    before = next(args for args in commands if args[:4] == ['connection', 'modify', '--temporary', 'uuid'])
    assert before[-3:] == ['6', '802-11-wireless.cloned-mac-address', 'ba:27:eb:00:00:01']
    assert ['connection', 'load', '/run/NetworkManager/system-connections/h.nmconnection',
                                   '/etc/h.nmconnection'] in commands and beside._run.copy is None
    assert commands[-1][:3] == ['connection', 'up', 'uuid']


@pytest.mark.parametrize('seen, address', [(None, '192.168.0.82'), ('', None)])
def test_the_network_can_be_given_up_for_the_hotspot(beside, seen, address):
    if seen is not None:
        beside._run.seen = seen
    beside.connect('Bodensee', 'geheim1234')
    assert wait_to_leave(beside).address == address
    switch(beside, leave=False)
    assert beside._run.hotspot_active and not beside._run.second
    assert beside._run.added_profiles == {} and beside.get_status().attempt is None
    assert beside._run.copy is None


def test_a_hotspot_that_was_never_saved_gets_its_settings_back(beside):
    beside._run.saved = False
    beside.connect('Bodensee', 'geheim1234')
    switch(beside)
    resets = [args for args in beside._run.commands() if args[-4:] == [
        '802-11-wireless.channel', '', '802-11-wireless.cloned-mac-address', '']]
    assert len(resets) == 1 and not any('load' in args for args in beside._run.commands())


def test_a_hotspot_closed_by_hand_ends_the_wait(beside, monkeypatch):
    monkeypatch.setattr(wifi, 'LEAVING_POLL', 0.01)
    beside.connect('Bodensee', 'geheim1234')
    wait_to_leave(beside)
    beside._run.hotspot_active = False
    beside._thread.join(2)
    assert beside._attempt.state == 'connected'


def test_a_lost_network_is_joined_again_while_the_hotspot_waits(beside, monkeypatch):
    monkeypatch.setattr(wifi, 'LEAVING_POLL', 0.01)
    beside.connect('Bodensee', 'geheim1234')
    wait_to_leave(beside)
    up = ['connection', 'up', 'id', wifi.TRIAL_PROFILE]
    tries = beside._run.commands().count(up)
    monkeypatch.setattr(beside, '_address', lambda device: None)
    for _ in range(200):
        if beside._run.commands().count(up) > tries:
            break
        time.sleep(0.01)
    assert beside._run.commands().count(up) > tries
    assert beside._leaving.address == '192.168.0.82' and beside._run.hotspot_active
    switch(beside)


def test_a_wrong_password_is_noticed_without_closing_the_hotspot(beside):
    beside._run.refuse = 'Error: Secrets were required, but not provided'
    beside.connect('Bodensee', 'falsch1234')
    beside._thread.join(2)
    assert (beside._attempt.state, beside._attempt.code) == ('failed', 'wifi_password')
    assert ['connection', 'down', 'uuid', HOTSPOT] not in beside._run.commands()
    assert beside._run.added_profiles == {} and not beside._run.second and beside._run.copy is None


def test_the_same_input_again_is_tried_with_the_hotspot_closed(beside):
    beside._run.refuse = 'Error: Secrets were required, but not provided'
    beside.connect('Bodensee', 'geheim1234')
    beside._thread.join(2)
    beside.connect('Bodensee', 'geheim1234')
    switch(beside)
    assert beside._attempt.state == 'connected'
    assert ['connection', 'down', 'uuid', HOTSPOT] in beside._run.commands()


@pytest.mark.parametrize('seen, refuse', [
    ('Bodensee:AA\\:BB:44:90\n', None), ('', None), (None, 'Error: Timeout expired')])
def test_where_both_at_once_do_not_work_the_hotspot_closes_first(beside, seen, refuse):
    if seen is not None:
        beside._run.seen = seen
    beside._run.refuse = refuse
    beside.connect('Bodensee', 'geheim1234')
    assert wait_to_leave(beside).address is None and beside._run.hotspot_active
    switch(beside)
    assert beside._attempt.state == 'connected'
    assert ['connection', 'down', 'uuid', HOTSPOT] in beside._run.commands()
    assert not beside._run.second


def test_a_network_nobody_searched_for_is_searched_before_the_hotspot_has_to_close(beside):
    fake, seen = beside._run, beside._run.seen
    fake.seen = ''

    def run(command, **kwargs):
        if 'scan' in command:
            fake.seen = seen
            return subprocess.CompletedProcess(command, 0, '', '')
        return fake(command, **kwargs)

    beside._run = run
    beside.connect('Bodensee', 'geheim1234')
    assert wait_to_leave(beside).address == '192.168.0.82'
    beside.leave_hotspot()
    beside._thread.join(2)
    assert beside._attempt.state == 'connected'


def test_the_second_interface_is_neither_the_wifi_device_nor_a_saved_network(plugin):
    answer = plugin._run.answer
    plugin._run.answer = lambda args: (
        f'{wifi.TRIAL_DEVICE}:wifi:connected\n' + DEVICES if 'DEVICE,TYPE,STATE' in args
        else f'{wifi.TRIAL_PROFILE}:{HOME}:802-11-wireless:no:0:yes\n' + answer(args)
        if args[:1] == ['-t'] and 'NAME,UUID' in args[2] else answer(args))
    assert plugin._wifi_device()[0] == 'wlan0'
    assert [p['name'] for p in plugin._profiles()] == ['preconfigured', 'phoniebox-hotspot']
