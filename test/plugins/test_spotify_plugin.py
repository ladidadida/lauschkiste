import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import MagicMock

import pytest

pytest.importorskip('lauschkiste_plugin_spotify', reason="the Spotify plugin is not installed")

from lauschkiste_plugin_spotify.backend import SpotifyBackend, raw_status
from lauschkiste_plugin_spotify.client import ReceiverClient, ReceiverError
from lauschkiste_plugin_spotify.process import Receiver, receiver_config

STATUS = {'username': 'kid', 'stopped': False, 'paused': False, 'volume': 25, 'volume_steps': 100,
          'context_uri': 'spotify:playlist:a',
          'shuffle_context': True, 'repeat_context': False,
          'track': {'uri': 'spotify:track:1', 'name': 'Song', 'artist_names': ['A', 'B'], 'album_name': 'Album',
                    'album_cover_url': 'https://img/1', 'position': 12500, 'duration': 200000}}
SEEN = []
PLAYLISTS = {'total': 2, 'offset': 0, 'limit': 50, 'items': [
    {'uri': 'spotify:playlist:a', 'name': 'Bedtime', 'owner_username': 'mum', 'image_url': 'https://img/a'},
    {'uri': 'spotify:playlist:b', 'name': 'Mix', 'owner_username': 'spotify', 'image_url': None}]}
ALBUMS = {'total': 1, 'offset': 0, 'limit': 50, 'items': [
    {'uri': 'spotify:album:c', 'name': 'Tales', 'artist_names': ['X', 'Y'], 'year': 2020, 'image_url': 'https://img/c'}]}
TRACKS = {'uri': 'spotify:playlist:a', 'ready': True, 'length': 2, 'cached': 2, 'tracks': [
    {'uri': 'spotify:track:1', 'track': {'name': 'One', 'artist_names': ['A'], 'album_name': 'Alb', 'duration': 90000,
                                          'album_cover_url': 'https://img/t1'}},
    {'uri': 'spotify:track:2', 'track': None}]}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _none(self):
        self.send_response(204)
        self.send_header('Content-Length', '0')
        self.end_headers()

    def _answer(self, body=None):
        data = json.dumps(body).encode() if body is not None else b''
        self.send_response(200 if body is not None else 204)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        SEEN.append(('GET', self.path, None))
        if self.path.startswith('/library/playlists'):
            return self._answer(PLAYLISTS) if SESSION[0] else self._none()
        if self.path.startswith('/library/albums'):
            return self._answer(ALBUMS) if SESSION[0] else self._none()
        if self.path.startswith('/context/tracks'):
            return self._answer(TRACKS)
        if self.path == '/status' and not SESSION[0]:
            self.send_response(204)
            self.send_header('Content-Length', '0')
            self.end_headers()
            return
        self._answer(STATUS)

    def do_POST(self):
        length = int(self.headers.get('Content-Length') or 0)
        SEEN.append(('POST', self.path, json.loads(self.rfile.read(length)) if length else None))
        self._answer()


SESSION = [True]


@pytest.fixture
def client():
    SESSION[:] = [True]
    SEEN.clear()
    httpd = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield ReceiverClient(httpd.server_port)
    httpd.shutdown()


def test_raw_status_maps_the_receiver_status():
    raw = raw_status(STATUS)
    assert raw['state'] == 'play' and raw['file'] == 'spotify:track:1'
    assert raw['elapsed'] == 12.5 and raw['duration'] == 200.0
    assert raw['artist'] == 'A, B' and raw['random'] is True


def test_raw_status_stopped_and_paused():
    assert raw_status({'stopped': True, 'track': STATUS['track']})['state'] == 'stop'
    assert raw_status({**STATUS, 'paused': True})['state'] == 'pause'
    assert raw_status({})['state'] == 'stop'


def test_play_album_sends_the_uri(client):
    backend = SpotifyBackend(client)
    try:
        backend.play_album('', '', 'spotify:playlist:abc')
        assert ('POST', '/player/play', {'uri': 'spotify:playlist:abc', 'paused': False}) in SEEN
    finally:
        backend.exit()


def test_playlist_position_is_saved_and_restored(client, tmp_path):
    positions_path = tmp_path / 'positions.json'
    backend = SpotifyBackend(client, positions_path=positions_path)
    backend.refresh()
    backend.exit()

    backend = SpotifyBackend(client, positions_path=positions_path)
    try:
        backend.play_album('', '', 'spotify:playlist:a')
        assert ('POST', '/player/play', {'uri': 'spotify:playlist:a', 'paused': False,
                                         'skip_to_uri': 'spotify:track:1', 'position': 12500}) in SEEN
    finally:
        backend.exit()


def test_other_playlist_starts_without_another_playlists_position(client, tmp_path):
    positions_path = tmp_path / 'positions.json'
    backend = SpotifyBackend(client, positions_path=positions_path)
    try:
        backend.play_album('', '', 'spotify:playlist:b')
        assert ('POST', '/player/play', {'uri': 'spotify:playlist:b', 'paused': False}) in SEEN
        assert json.loads(positions_path.read_text())['spotify:playlist:a'] == {
            'track_uri': 'spotify:track:1', 'position_ms': 12500, 'duration_ms': 200000}
    finally:
        backend.exit()


def test_finished_playlist_starts_from_the_beginning_next_time(client, tmp_path, monkeypatch):
    positions_path = tmp_path / 'positions.json'
    positions_path.write_text(json.dumps({'spotify:playlist:a': {
        'track_uri': 'spotify:track:1', 'position_ms': 190000}}))
    monkeypatch.setitem(STATUS, 'stopped', True)
    monkeypatch.setitem(STATUS, 'track', {**STATUS['track'], 'position': 199000})
    backend = SpotifyBackend(client, positions_path=positions_path)
    try:
        backend.refresh()
        backend.play_album('', '', 'spotify:playlist:a')
        assert ('POST', '/player/play', {'uri': 'spotify:playlist:a', 'paused': False}) in SEEN
        assert json.loads(positions_path.read_text()) == {}
    finally:
        backend.exit()


def test_stopped_playlist_without_a_track_clears_a_finished_position(client, tmp_path, monkeypatch):
    positions_path = tmp_path / 'positions.json'
    positions_path.write_text(json.dumps({'spotify:playlist:a': {
        'track_uri': 'spotify:track:1', 'position_ms': 199000, 'duration_ms': 200000}}))
    monkeypatch.setitem(STATUS, 'stopped', True)
    monkeypatch.setitem(STATUS, 'track', None)
    backend = SpotifyBackend(client, positions_path=positions_path)
    try:
        backend.refresh()
        assert json.loads(positions_path.read_text()) == {}
    finally:
        backend.exit()


@pytest.mark.parametrize('uri', [None, '', 'https://example.org', 'spotify:'])
def test_play_rejects_what_is_not_a_spotify_address(client, uri):
    backend = SpotifyBackend(client)
    try:
        with pytest.raises(ValueError):
            backend.play_album('', '', uri)
        with pytest.raises(ValueError):
            backend.play_single(uri or '')
        assert not [call for call in SEEN if call[0] == 'POST']
    finally:
        backend.exit()


def test_transport_and_volume(client):
    backend = SpotifyBackend(client)
    try:
        backend.refresh()
        backend.seek(30)
        backend.set_volume(40)
        backend.shuffle()
        backend.pause(0)
        assert ('POST', '/player/seek', {'position': 30000}) in SEEN
        assert ('POST', '/player/volume', {'volume': 40}) in SEEN
        assert ('POST', '/player/shuffle_context', {'shuffle_context': False}) in SEEN
        assert ('POST', '/player/resume', None) in SEEN
        assert backend.get_volume() == 25
    finally:
        backend.exit()


def test_status_callback_only_while_active(client):
    backend = SpotifyBackend(client, poll_sec=0.05)
    callback = MagicMock()
    backend.set_status_callback(callback)
    try:
        backend.refresh()
        callback.assert_not_called()
        backend.set_active(True)
        for _ in range(100):
            if callback.called:
                break
            threading.Event().wait(0.02)
        assert callback.call_args[0][0]['title'] == 'Song'
    finally:
        backend.exit()


def test_unsupported_operations_raise():
    backend = SpotifyBackend(ReceiverClient(1))
    try:
        for call in (lambda: backend.play_files(['a']), lambda: backend.play_folder('a')):
            with pytest.raises(NotImplementedError):
                call()
    finally:
        backend.exit()


def test_unreachable_receiver_is_a_stop_status():
    backend = SpotifyBackend(ReceiverClient(1))
    try:
        assert backend.refresh()['state'] == 'stop'
        with pytest.raises(ReceiverError):
            backend.next()
    finally:
        backend.exit()


def test_spotify_playlist_is_exposed_as_a_queue_and_can_jump(client):
    backend = SpotifyBackend(client)
    try:
        backend.refresh()
        assert [(entry['file'], entry['title'], entry['duration']) for entry in backend.playlistinfo()] == [
            ('spotify:track:1', 'One', 90.0),
            ('spotify:track:2', None, None),
        ]
        backend.jump(1)
        assert ('POST', '/player/play',
                {'uri': 'spotify:playlist:a', 'paused': False, 'skip_to_uri': 'spotify:track:2'}) in SEEN
    finally:
        backend.exit()


def test_receiver_config_and_missing_binary(tmp_path):
    config = receiver_config(device_name='Box', port=3700, audio_backend='alsa', audio_device='', bitrate=999,
                             initial_volume=150)
    assert config['bitrate'] == 160 and config['initial_volume'] == 100
    assert config['server'] == {'enabled': True, 'address': '127.0.0.1', 'port': 3700}
    assert 'audio_device' not in config
    receiver = Receiver('no-such-go-librespot', tmp_path)
    assert receiver.start(config) is False and 'not installed' in receiver.error


def test_find_binary_prefers_the_one_setup_installed(tmp_path, monkeypatch):
    import lauschkiste.common.paths
    from lauschkiste_plugin_spotify.process import find_binary
    lauschkiste.common.paths.set_home(tmp_path)
    try:
        assert find_binary('no-such-go-librespot') is None
        (tmp_path / 'bin').mkdir()
        (tmp_path / 'bin' / 'go-librespot').write_text('')
        assert find_binary('go-librespot') == str(tmp_path / 'bin' / 'go-librespot')
        assert find_binary(str(tmp_path / 'elsewhere')) is None
        assert find_binary(str(tmp_path / 'bin' / 'go-librespot')) == str(tmp_path / 'bin' / 'go-librespot')
    finally:
        lauschkiste.common.paths.set_home(None)


def test_play_without_a_session_says_so_instead_of_doing_nothing(client):
    from lauschkiste.contract import OperationError
    SESSION[0] = False
    backend = SpotifyBackend(client)
    try:
        with pytest.raises(OperationError) as raised:
            backend.play_album('', '', 'spotify:playlist:abc')
        assert raised.value.status == 409 and raised.value.code == 'spotify_not_connected'
        assert not [call for call in SEEN if call[0] == 'POST']
    finally:
        backend.exit()


def test_play_with_the_receiver_down_is_unavailable():
    from lauschkiste.contract import OperationError
    backend = SpotifyBackend(ReceiverClient(1))
    try:
        with pytest.raises(OperationError) as raised:
            backend.play_album('', '', 'spotify:playlist:abc')
        assert raised.value.status == 503
    finally:
        backend.exit()


def test_source_lists_playlists_and_albums(client):
    from lauschkiste_plugin_spotify.source import SpotifySource
    source = SpotifySource(client)
    items = source.list_items(None)
    assert [(i['album'], i['albumartist'], i['content_type']) for i in items] == [
        ('Bedtime', 'mum', 'playlist'), ('Mix', 'Spotify', 'playlist'), ('Tales', 'X, Y', 'album')]
    assert items[0]['content_uri'] == 'spotify:playlist:a' and items[0]['cover_url'] == 'https://img/a'
    assert [i['album'] for i in source.list_items(['album'])] == ['Tales']
    count = len(SEEN)
    source.list_items(None)
    assert len(SEEN) == count, "the list is cached for a moment"
    source.refresh()
    source.list_items(None)
    assert len(SEEN) > count
    assert source.describe()['views'][0]['kind'] == 'items'


def test_source_without_a_session_explains_how_to_sign_in(client):
    from lauschkiste_plugin_spotify.source import CONNECT_URI, SpotifySource
    SESSION[0] = False
    source = SpotifySource(client, box_name='Box')
    items = source.list_items(['playlist'])
    assert len(items) == 1 and items[0]['album'] == 'Connect Spotify' and 'Box' in items[0]['albumartist']
    assert items[0]['content_uri'] == CONNECT_URI
    assert source.list_songs('', '', CONNECT_URI) == []
    backend = SpotifyBackend(client)
    try:
        from lauschkiste.contract import OperationError
        with pytest.raises(OperationError) as raised:
            backend.play_album('', '', CONNECT_URI)
        assert raised.value.code == 'spotify_not_connected'
    finally:
        backend.exit()


def test_source_lists_the_tracks_of_a_playlist(client):
    from lauschkiste_plugin_spotify.source import SpotifySource
    source = SpotifySource(client)
    songs = source.list_songs('mum', 'Bedtime', 'spotify:playlist:a')
    assert [s['file'] for s in songs] == ['spotify:track:1', 'spotify:track:2']
    assert songs[0]['title'] == 'One' and songs[0]['artist'] == 'A' and songs[0]['duration'] == 90.0
    assert songs[1]['title'] == 'spotify:track:2', "a track whose details are not known yet shows its address"
    assert source.cover('spotify:track:1') == 'https://img/t1'
    assert ('GET', '/context/tracks?uri=spotify:playlist:a', None) in SEEN


def test_receiver_config_lets_the_library_list_tracks():
    config = receiver_config(device_name='Box', port=3700, audio_backend='alsa', audio_device='', bitrate=160,
                             initial_volume=50)
    assert config['metadata']['enabled'] is True
