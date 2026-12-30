from types import SimpleNamespace
from unittest.mock import Mock

import pytest

pytest.importorskip('lauschkiste_plugin_phone_audio', reason="the phone_audio plugin package is not installed")

import lauschkiste.common.paths
from lauschkiste.framework import OperationError
from lauschkiste.modules.player.coordinator import PlayerCoordinator
from lauschkiste_plugin_phone_audio import AUDIO_SOURCE_UUID, CONNECT_SOUND, PhoneAudio
from lauschkiste_plugin_phone_audio.bluez import ADAPTER, CONTROL, DEVICE, PLAYER, TRANSPORT, Bluez, BluezError

HCI = '/org/bluez/hci0'
MUM, DAD, GUEST = 'AA:00:00:00:00:01', 'AA:00:00:00:00:02', 'AA:00:00:00:00:03'


def path_of(address):
    return f"{HCI}/dev_{address.replace(':', '_')}"


class FakeBluez(Bluez):
    """The mirror of the real one, without D-Bus; Connect and Disconnect take effect at once."""

    def __init__(self, on_change, authorize):
        super().__init__(on_change, authorize)
        self.objects = {HCI: {ADAPTER: {'Powered': True}}}
        self.sent = []
        self.reachable = {MUM, DAD}
        self._owner = ':1.1'

    def open(self):
        pass

    def close(self):
        pass

    def add(self, address, name, connected=False, **properties):
        self.objects[path_of(address)] = {DEVICE: {'Address': address, 'Alias': name, 'Paired': True,
                                                   'Connected': connected, 'UUIDs': [AUDIO_SOURCE_UUID], **properties}}

    def connected(self):
        return [entry['Address'] for _, entry in self.find(DEVICE) if entry.get('Connected')]

    def play(self, address, status='playing', title='Tatort', active=True):
        path = path_of(address)
        self.objects[f'{path}/player0'] = {PLAYER: {'Status': status, 'Position': 4000,
                                                    'Track': {'Title': title, 'Artist': 'ARD', 'Duration': 60000}}}
        self.objects[f'{path}/fd0'] = {TRANSPORT: {'State': 'active' if active else 'idle'}}
        self.objects[path][CONTROL] = {'Player': f'{path}/player0'}

    def set(self, path, interface, name, signature, value):
        self.objects[path][interface][name] = value

    def get(self, path, interface, name):
        return self.objects[path][interface][name]

    def send(self, path, interface, method):
        self.sent.append((path.rsplit('/', 1)[-1], method))
        if method == 'Disconnect':
            self.objects[path][DEVICE]['Connected'] = False

    def call(self, path, interface, method, signature=None, body=(), timeout=5.0):
        if method == 'RemoveDevice':
            del self.objects[body[0]]
        elif method == 'Connect':
            if self.objects[path][DEVICE]['Address'] not in self.reachable:
                raise BluezError('org.bluez.Error.Failed', 'Host is down')
            self.objects[path][DEVICE]['Connected'] = True
        return ()


class LocalBackend:
    def __init__(self):
        self.state = 'stop'

    def play(self):
        self.state = 'play'

    def stop(self):
        self.state = 'stop'

    def pause(self, state=1):
        if self.state == 'play' and state:
            self.state = 'pause'

    def play_folder(self, folder, recursive=False):
        self.state = 'play'

    def playerstatus(self):
        return {'state': self.state}


class FakePlayer:
    """The real coordinator behind the operations the plugin uses."""

    def __init__(self):
        self.coordinator = PlayerCoordinator()
        self.local = LocalBackend()
        self.coordinator.register_backend('local_audio', self.local)
        self.backends = SimpleNamespace(register=self._register)
        self.statuses = []

    def _register(self, name, backend):
        backend.set_status_callback(self.statuses.append)
        self.coordinator.register_backend(name, backend)

    def select_backend(self, name, pause=False):
        if pause:
            self.coordinator.pause()
        self.coordinator.select_backend(name, stop=not pause)

    def playerstatus(self):
        return SimpleNamespace(state=self.coordinator.playerstatus()['state'])

    def get_default_backend(self):
        return SimpleNamespace(name=self.coordinator.get_default_backend())


class FakeSound:
    def __init__(self):
        self.there = True
        self.muted = True

    def set_muted(self, muted):
        if self.there:
            self.muted = muted
        return self.there


class Box:
    def __init__(self):
        self.time = 1000.0
        self.jobs = []
        self.player = FakePlayer()
        self.plugin = PhoneAudio(bluez=FakeBluez, now=lambda: self.time, sound=FakeSound)
        self.sound = self.plugin._sound
        self.bluez = self.plugin._bluez
        self.published = []
        self.ctx = Mock()
        self.ctx.modules.player = self.player
        self.ctx.config.get = lambda *keys, default=None: default
        self.ctx.executor.return_value.submit = lambda job, *args: self.jobs.append((job, args))
        self.ctx.publish = lambda event, status: self.published.append(status)
        self.plugin.start(self.ctx)

    def tick(self, seconds=0.0):
        self.time += seconds
        self.plugin._on_change()
        self.plugin.tick()

    def work(self):
        jobs, self.jobs = self.jobs, []
        for job, args in jobs:
            job(*args)
        self.tick()

    @property
    def active(self):
        return self.player.coordinator.get_active_backend()

    @property
    def shown(self):
        return self.player.coordinator.playerstatus()


@pytest.fixture
def box(tmp_path):
    lauschkiste.common.paths.set_home(tmp_path)
    box = Box()
    box.bluez.add(MUM, "Mum's phone")
    box.bluez.add(DAD, "Dad's phone")
    box.tick()
    yield box
    lauschkiste.common.paths.set_home(None)


# -- which phone may play ----------------------------------------------------------------------------


def test_automatic_gives_the_box_to_the_first_phone_and_keeps_it_there(box):
    assert box.bluez._authorize('connect', path_of(DAD))
    box.bluez.objects[path_of(DAD)][DEVICE]['Connected'] = True
    box.tick()
    assert not box.bluez._authorize('connect', path_of(MUM))
    box.bluez.objects[path_of(MUM)][DEVICE]['Connected'] = True
    box.tick()
    assert box.bluez.connected() == [DAD]

    box.bluez.objects[path_of(DAD)][DEVICE]['Connected'] = False
    box.tick()
    assert box.bluez._authorize('connect', path_of(MUM))


def test_a_chosen_phone_is_connected_and_the_other_one_disconnected(box):
    box.bluez.objects[path_of(MUM)][DEVICE]['Connected'] = True
    box.tick()
    status = box.plugin.select(DAD.lower())
    assert [phone.connecting for phone in status.phones] == [False, True]
    assert status.choice == 'auto' and box.bluez.connected() == [MUM]

    box.work()
    assert box.bluez.connected() == [DAD]
    assert box.plugin.get_status().choice == DAD
    assert not box.bluez._authorize('connect', path_of(MUM))

    box.bluez.objects[path_of(DAD)][DEVICE]['Connected'] = False
    box.tick(3600)
    assert not box.bluez._authorize('connect', path_of(MUM))
    assert box.bluez._authorize('connect', path_of(DAD))


def test_an_unreachable_phone_changes_nothing(box):
    box.plugin.select(MUM)
    box.work()
    box.bluez.reachable = {MUM}
    box.plugin.select(DAD)
    box.work()
    status = box.plugin.get_status()
    assert (status.choice, status.unreachable, box.bluez.connected()) == (MUM, DAD, [MUM])
    assert box.plugin.select('auto').unreachable is None


def test_the_last_choice_wins_while_a_phone_is_being_connected(box):
    box.plugin.select(DAD)
    box.plugin.select('off')
    box.work()
    assert box.plugin.get_status().choice == 'off'
    assert box.bluez.connected() == []


def test_off_disconnects_every_phone_and_refuses_new_ones(box):
    box.bluez.objects[path_of(MUM)][DEVICE]['Connected'] = True
    box.tick()
    box.plugin.select('off')
    box.tick()
    assert box.bluez.connected() == []
    assert not box.bluez._authorize('connect', path_of(MUM))


def test_the_choice_survives_a_restart_and_the_phone_is_connected_again(box):
    box.plugin.select(DAD)
    box.work()
    again = Box()
    again.bluez.add(MUM, "Mum's phone")
    again.bluez.add(DAD, "Dad's phone")
    assert again.plugin.get_status().choice == DAD
    again.plugin._reconnect()
    assert again.bluez.connected() == [DAD]


def test_no_phone_is_trusted_but_other_devices_stay_untouched(box):
    box.bluez.objects[path_of(MUM)][DEVICE]['Trusted'] = True
    box.bluez.add(GUEST, 'Headphones', connected=True, Trusted=True, UUIDs=['0000110b-0000-1000-8000-00805f9b34fb'])
    box.tick()
    assert box.bluez.objects[path_of(MUM)][DEVICE]['Trusted'] is False
    assert box.bluez.objects[path_of(GUEST)][DEVICE]['Trusted'] is True
    assert box.bluez.connected() == [GUEST]
    assert [phone.id for phone in box.plugin.get_status().phones] == [MUM, DAD]


def test_unknown_phones_are_refused(box):
    with pytest.raises(OperationError) as error:
        box.plugin.select(GUEST)
    assert error.value.status == 404


# -- pairing -----------------------------------------------------------------------------------------


def test_a_phone_pairs_only_while_the_window_is_open_and_then_gets_the_box(box):
    box.plugin.select(MUM)
    box.work()
    assert not box.bluez._authorize('pair', path_of(GUEST))

    assert box.plugin.pair().pairing_seconds == 120
    adapter = box.bluez.objects[HCI][ADAPTER]
    assert adapter['Discoverable'] and adapter['Pairable'] and adapter['DiscoverableTimeout'] == 120
    assert box.bluez._authorize('pair', path_of(GUEST))

    box.bluez.add(GUEST, 'Guest', connected=True, UUIDs=[])
    box.tick()
    assert not adapter['Discoverable'] and not adapter['Pairable']
    assert box.bluez.connected() == [GUEST]
    box.bluez.objects[path_of(GUEST)][DEVICE]['UUIDs'] = [AUDIO_SOURCE_UUID]
    box.tick()
    status = box.plugin.get_status()
    assert (status.choice, status.pairing_seconds, box.bluez.connected()) == (GUEST, None, [GUEST])


def test_the_window_closes_after_its_time(box):
    box.plugin.select('off')
    assert box.plugin.pair(1).choice == 'auto'
    box.tick(61)
    assert box.plugin.get_status().pairing_seconds is None
    assert not box.bluez.objects[HCI][ADAPTER]['Discoverable']
    assert not box.bluez._authorize('pair', path_of(GUEST))


def test_phones_are_renamed_and_forgotten(box):
    box.plugin.select(DAD)
    box.work()
    assert box.plugin.rename(DAD, ' Papa ').phones[1].name == 'Papa'
    status = box.plugin.forget(DAD)
    assert [phone.id for phone in status.phones] == [MUM]
    assert status.choice == 'auto'


def test_without_an_adapter_nothing_can_be_paired(box):
    box.bluez.objects = {}
    box.tick()
    assert not box.plugin.get_status().available
    with pytest.raises(OperationError):
        box.plugin.pair()


# -- the player --------------------------------------------------------------------------------------


def connect_and_play(box, address=MUM, **playing):
    box.bluez.objects[path_of(address)][DEVICE]['Connected'] = True
    box.bluez.play(address, **playing)
    box.tick()


def test_a_phone_waits_while_the_box_plays_until_someone_switches(box):
    sound = box.ctx.modules.jingle.play
    box.player.local.play()
    connect_and_play(box)
    assert box.active == 'local_audio' and box.player.local.state == 'play'
    assert box.bluez.sent == [('player0', 'Pause')] and box.sound.muted
    sound.assert_called_once_with(str(CONNECT_SOUND))
    assert CONNECT_SOUND.is_file()

    box.bluez.play(MUM, status='paused', active=False)
    box.tick(400)
    box.bluez.play(MUM)
    box.tick()
    assert box.bluez.sent == [('player0', 'Pause')] * 2 and box.player.local.state == 'play'
    box.bluez.play(MUM, status='paused', active=False)
    box.tick(400)

    box.plugin.play()
    assert box.active == 'phone' and box.player.local.state == 'pause'
    assert box.bluez.sent[-1] == ('player0', 'Play')
    box.tick(1)
    assert box.active == 'phone'
    box.bluez.play(MUM)
    box.tick()
    assert box.shown['state'] == 'play' and not box.sound.muted
    sound.assert_called_once()


def test_without_a_phone_there_is_nothing_to_switch_to(box):
    box.player.local.play()
    with pytest.raises(OperationError) as error:
        box.plugin.play()
    assert error.value.status == 409 and box.player.local.state == 'play'


def test_a_phone_that_plays_gets_a_silent_box_and_is_shown(box):
    box.player.local.play()
    box.player.local.pause()
    connect_and_play(box)
    assert box.active == 'phone' and box.player.local.state == 'pause'
    box.ctx.modules.jingle.play.assert_not_called()
    assert box.shown == {'state': 'play', 'name': "Mum's phone", 'title': 'Tatort', 'artist': 'ARD', 'album': None,
                         'duration': 60.0, 'elapsed': 4}
    assert [phone.playing for phone in box.plugin.get_status().phones] == [True, False]
    box.tick(3)
    assert box.shown['elapsed'] == 7

    box.bluez.objects[path_of(MUM)][DEVICE]['Connected'] = False
    box.tick()
    assert box.active == 'local_audio' and box.player.local.state == 'pause'


def test_the_buttons_of_the_box_control_the_phone(box):
    connect_and_play(box)
    coordinator = box.player.coordinator
    coordinator.pause()
    coordinator.next()
    coordinator.prev()
    assert box.bluez.sent == [('player0', 'Pause'), ('player0', 'Next'), ('player0', 'Previous')]
    box.bluez.play(MUM, status='paused', active=False)
    box.tick()
    assert box.shown['state'] == 'pause'
    coordinator.toggle()
    assert box.bluez.sent[-1] == ('player0', 'Play')
    with pytest.raises(NotImplementedError):
        coordinator.seek(10)


def test_a_card_takes_the_box_back_until_it_is_silent(box):
    connect_and_play(box)
    box.player.coordinator.play_folder('Pippi')
    assert box.bluez.sent == [('player0', 'Pause')]
    box.tick()
    assert box.active == 'local_audio' and box.player.local.state == 'play'

    box.bluez.play(MUM, status='paused')
    box.tick()
    box.tick(20)
    assert box.active == 'local_audio'
    box.bluez.play(MUM, status='paused', active=False)
    box.tick()
    box.player.local.stop()
    box.bluez.play(MUM)
    box.tick()
    assert box.active == 'phone'


def test_the_sound_of_a_phone_is_let_through_as_soon_as_it_is_there(box):
    box.sound.there = False
    connect_and_play(box)
    assert box.active == 'phone' and box.plugin._sound_missing
    box.sound.there = True
    box.tick(0.1)
    assert not box.plugin._sound_missing and not box.sound.muted
    box.player.coordinator.play_folder('Pippi')
    box.tick()
    assert box.sound.muted


def test_a_phone_that_ignores_the_stop_is_disconnected(box):
    connect_and_play(box)
    box.player.coordinator.stop()
    box.tick()
    assert box.shown['state'] == 'pause' and box.bluez.connected() == [MUM]
    box.tick(6)
    assert box.bluez.connected() == []


def test_a_notification_does_not_interrupt_the_box(box):
    box.player.local.play()
    connect_and_play(box, status='paused')
    box.tick(2)
    assert box.active == 'local_audio' and box.player.local.state == 'play'
    assert box.bluez.sent == [] and box.sound.muted
    box.player.local.stop()
    box.tick(4)
    assert box.active == 'phone'


def test_a_silent_phone_gives_the_player_back(box):
    connect_and_play(box)
    box.bluez.play(MUM, status='paused', active=False)
    box.tick(200)
    assert box.active == 'phone'
    box.tick(200)
    assert box.active == 'local_audio'
    assert box.bluez.connected() == [MUM]


def test_changes_are_published_once(box):
    connect_and_play(box)
    count = len(box.published)
    box.tick(1)
    box.tick(1)
    assert len(box.published) == count


def test_bluetooth_is_opened_beside_the_start_and_the_last_phone_comes_back(box):
    box.bluez.reachable.add(MUM)
    box.plugin.select(MUM)
    box.work()
    again = Box()
    again.bluez.add(MUM, "Mum's phone")
    again.bluez.reachable.add(MUM)
    again.plugin._open()
    assert again.plugin._paired == {MUM}
    again.work()
    assert again.bluez.connected() == [MUM]


def test_the_box_is_called_like_in_the_network_or_as_set(box, monkeypatch):
    monkeypatch.setattr('socket.gethostname', lambda: 'box-anna')
    adapter = box.bluez.objects[HCI][ADAPTER]
    box.plugin.settings_changed({'device_name': ''})
    box.tick()
    assert adapter['Alias'] == 'box-anna'
    box.ctx.config.get = lambda *keys, default=None: 'Annas Box' if keys == ('device_name',) else default
    box.plugin.settings_changed({'device_name': 'Annas Box'})
    box.tick()
    assert adapter['Alias'] == 'Annas Box'
