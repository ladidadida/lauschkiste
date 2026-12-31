import subprocess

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
        if self.fail and ('connect' in args or 'up' in args):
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


def test_saving_an_unavailable_network_creates_an_autoconnect_profile_without_connecting(plugin):
    networks = plugin.save_network(' Bodensee ', 'geheim1234', hidden=True)
    saved = next(args for _, args in plugin._run.calls if args[:3] == ['connection', 'add', 'type'])
    assert saved == [
        'connection', 'add', 'type', 'wifi', 'ifname', 'wlan0', 'con-name', 'Bodensee', 'ssid', 'Bodensee',
        'connection.autoconnect', 'yes', 'wifi-sec.key-mgmt', 'wpa-psk', 'wifi-sec.psk', 'geheim1234',
        '802-11-wireless.hidden', 'yes',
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
    plugin.forget('preconfigured')
    assert (True, ['connection', 'delete', 'uuid', HOME]) in plugin._run.calls


def test_from_the_hotspot_it_is_closed_first_then_the_network_is_joined(plugin):
    plugin._run.hotspot_active = True
    status = plugin.connect('Bodensee', 'geheim1234')
    assert status.attempt.state in ('connecting', 'connected') and status.attempt.ssid == 'Bodensee'
    plugin._thread.join(2)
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
    plugin._thread.join(2)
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
    plugin._thread.join(2)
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
