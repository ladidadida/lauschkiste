import hashlib
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import Mock
from urllib.parse import parse_qs, urlsplit

import pytest
import requests

pytest.importorskip('lauschkiste_plugin_music_servers', reason="the music servers plugin package is not installed")

from lauschkiste.common.config import ConfigHandler
from lauschkiste.common.publishing.bus import EventBus
from lauschkiste.modules.library.module import Library
from lauschkiste.framework import OperationError
from lauschkiste.framework.manager import ModuleManager
from lauschkiste.modules.player.module import Player
from lauschkiste_plugin_music_servers import Jellyfin, OpenSubsonic
from lauschkiste_plugin_music_servers.jellyfin import JellyfinClient
from lauschkiste_plugin_music_servers.opensubsonic import OpenSubsonicClient
from lauschkiste_plugin_music_servers.source import MusicServerSource

PASSWORD = 'sesame'
AUDIO = b'audio' * 100
PNG = b'\x89PNG'

SONGS = [{'id': f's/{n}', 'title': f'Song {n}', 'artist': 'Singer', 'album': 'Loud', 'track': n, 'duration': 60 + n,
          'coverArt': 'al-1'} for n in (1, 2)]
ENTRIES = [{'Id': f'j{n}', 'Type': 'Audio', 'Name': f'Song {n}', 'Artists': ['Singer', 'Guest'], 'Album': 'Loud',
            'AlbumArtist': 'Band', 'AlbumId': 'ja', 'AlbumPrimaryImageTag': 'tag', 'IndexNumber': n,
            'RunTimeTicks': (60 + n) * 10_000_000} for n in (1, 2)]


def allowed(args):
    if 'apiKey' in args:
        return args['apiKey'] == 'key' and 'u' not in args
    return args.get('t') == hashlib.md5((PASSWORD + args['s']).encode()).hexdigest()


class Handler(BaseHTTPRequestHandler):
    down = False
    tokens = set()
    logins = 0
    seen = []

    def log_message(self, *args):
        pass

    def reply(self, body, status=200, media_type='application/json'):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header('Content-Type', media_type)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def subsonic(self, method, args):
        def answer(**body):
            self.reply({'subsonic-response': {'status': 'ok', **body}})

        def failed(code, message):
            self.reply({'subsonic-response': {'status': 'failed', 'error': {'code': code, 'message': message}}})

        if not allowed(args):
            return failed(40, 'Wrong username or password')
        if method == 'getAlbumList2':
            total = 501
            start = int(args['offset'])
            return answer(albumList2={'album': [
                {'id': f'a{n}', 'name': f'Album {n}', 'artist': 'Band', 'coverArt': f'al-{n}'}
                for n in range(start, min(start + int(args['size']), total))]})
        if method == 'getPlaylists':
            return answer(playlists={'playlist': [{'id': 'p1', 'name': 'Evening'}]})
        if method == 'getAlbum' and args['id'] == 'a1':
            return answer(album={'id': 'a1', 'artist': 'Band', 'song': SONGS})
        if method == 'getPlaylist':
            return answer(playlist={'entry': SONGS[:1]})
        if method == 'getSong' and args['id'] == 's/2':
            return answer(song=SONGS[1])
        if method == 'search3':
            return answer(searchResult3={'song': SONGS} if args['query'] == 'song' else {})
        if method == 'stream' and args['format'] == 'raw':
            return self.reply(AUDIO, media_type='audio/mpeg')
        if method == 'getCoverArt' and args['id'] == 'al-1':
            return self.reply(PNG, media_type='image/png')
        return failed(70, 'Not found')

    def jellyfin(self, path, args):
        token = self.headers['Authorization'].partition('Token="')[2].rstrip('"')
        if token not in type(self).tokens:
            return self.reply({}, 401)
        if path == '/Items/ja/Images/Primary':
            return self.reply(PNG, media_type='image/png')
        if path == '/Audio/j1/stream':
            return self.reply(AUDIO, media_type='audio/mpeg')
        if args.get('userId') != 'user1':
            return self.reply({}, 400)
        if path == '/Playlists/jp/Items':
            return self.reply({'Items': [*ENTRIES[:1], {'Id': 'v', 'Type': 'Video'}]})
        if path != '/Items':
            return self.reply({}, 404)
        kind = args.get('includeItemTypes')
        if args.get('ids') == 'j2':
            return self.reply({'Items': ENTRIES[1:]})
        if kind == 'MusicAlbum':
            return self.reply({'Items': [{'Id': 'ja', 'Name': 'Loud', 'AlbumArtist': 'Band',
                                          'ImageTags': {'Primary': 'tag'}}]})
        if kind == 'Playlist':
            return self.reply({'Items': [{'Id': 'jp', 'Name': 'Evening', 'MediaType': 'Audio'},
                                         {'Id': 'jv', 'Name': 'Films', 'MediaType': 'Video'}]})
        if args.get('parentId') == 'ja' or args.get('searchTerm') == 'song':
            return self.reply({'Items': ENTRIES})
        if args.get('ids') == 'malformed':
            return self.reply({'Items': [{'Id': 'library', 'Name': 'Music'}]})
        return self.reply({'Items': []})

    def do_GET(self):
        url = urlsplit(self.path)
        type(self).seen.append(url.path)
        args = {key: values[0] for key, values in parse_qs(url.query).items()}
        if type(self).down:
            return self.reply({}, 500)
        if url.path.startswith('/rest/'):
            return self.subsonic(url.path[len('/rest/'):], args)
        return self.jellyfin(url.path, args)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        if body != {'Username': 'box', 'Pw': PASSWORD}:
            return self.reply({}, 401)
        type(self).logins += 1
        type(self).tokens = {f'token{type(self).logins}'}
        self.reply({'AccessToken': f'token{type(self).logins}', 'User': {'Id': 'user1'}})


@pytest.fixture
def server():
    Handler.down, Handler.tokens, Handler.logins, Handler.seen = False, set(), 0, []
    httpd = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{httpd.server_port}'
    httpd.shutdown()
    httpd.server_close()


def source_with(client, name):
    source = MusicServerSource(name, name)
    source.configure(client, 10)
    return source


@pytest.fixture
def subsonic(server):
    return source_with(OpenSubsonicClient(server + '/', username='box', password=PASSWORD), 'opensubsonic')


@pytest.fixture
def jellyfin(server):
    return source_with(JellyfinClient(server, 'box', PASSWORD), 'jellyfin')


def fetch(source, song_url):
    url, headers = source.resolve(song_url)
    return requests.get(url, headers=headers, timeout=5).content


def test_subsonic_lists_playlists_and_all_pages_of_albums(subsonic):
    items = subsonic.list_items(None)
    assert len(items) == 502
    assert items[0] == {'content_type': 'playlist', 'albumartist': None, 'album': 'Evening',
                        'content_uri': 'opensubsonic:playlist:p1', 'cover_url': None}
    assert items[2]['content_uri'] == 'opensubsonic:album:a1'
    assert items[2]['cover_url'] == '/api/v1/opensubsonic/covers/al-1'
    assert [item['album'] for item in subsonic.list_items(['playlist'])] == ['Evening']


def test_subsonic_songs_metadata_and_stream(subsonic):
    songs = subsonic.list_songs('Band', 'Album 1', 'opensubsonic:album:a1')
    assert [song['file'] for song in songs] == ['opensubsonic://s%2F1', 'opensubsonic://s%2F2']
    assert songs[0]['albumartist'] == 'Band' and songs[0]['duration'] == 61
    assert subsonic.list_songs('Band', 'Album 1', None) == songs
    assert len(subsonic.list_songs('', 'Evening', 'opensubsonic:playlist:p1')) == 1
    assert subsonic.list_songs('', 'x', 'opensubsonic:album:gone') == []
    assert subsonic.list_songs('', 'x', 'other:album:a1') == []
    assert fetch(subsonic, songs[0]['file']) == AUDIO


def test_song_metadata_is_remembered_and_fetched_when_unknown(subsonic):
    assert subsonic.get_song('opensubsonic://s%2F2')['title'] == 'Song 2'
    assert subsonic.cover('opensubsonic://s%2F2') == '/api/v1/opensubsonic/covers/al-1'
    assert Handler.seen == ['/rest/getSong']
    assert subsonic.get_song('opensubsonic://gone') is None


def test_subsonic_api_key_and_refused_login(server):
    assert source_with(OpenSubsonicClient(server, api_key='key'), 'opensubsonic').search('song')
    refused = source_with(OpenSubsonicClient(server, username='box', password='wrong'), 'opensubsonic')
    with pytest.raises(OperationError, match='refused the login'):
        refused.list_items(None)
    assert refused.status()['reachable'] is False


def test_jellyfin_lists_music_only(jellyfin):
    assert [(item['album'], item['content_uri'], item['cover_url']) for item in jellyfin.list_items(None)] == [
        ('Evening', 'jellyfin:playlist:jp', None),
        ('Loud', 'jellyfin:album:ja', '/api/v1/jellyfin/covers/ja')]


def test_jellyfin_songs_metadata_and_stream(jellyfin):
    songs = jellyfin.list_songs('Band', 'Loud', 'jellyfin:album:ja')
    assert songs[0] == {'file': 'jellyfin://j1', 'title': 'Song 1', 'artist': 'Singer, Guest', 'album': 'Loud',
                        'albumartist': 'Band', 'track': 1, 'duration': 61.0,
                        'cover_url': '/api/v1/jellyfin/covers/ja'}
    assert [song['title'] for song in jellyfin.list_songs('', 'Evening', 'jellyfin:playlist:jp')] == ['Song 1']
    assert jellyfin.get_song('jellyfin://j2')['title'] == 'Song 2'
    assert jellyfin.get_song('jellyfin://malformed') is None
    assert fetch(jellyfin, 'jellyfin://j1') == AUDIO
    assert Handler.logins == 1


def test_jellyfin_logs_in_again_when_the_token_is_revoked(jellyfin):
    assert jellyfin.search('song')
    Handler.tokens = set()
    assert jellyfin.search('song')
    assert Handler.logins == 2


def test_jellyfin_refused_login(server):
    with pytest.raises(OperationError, match='refused the user name'):
        source_with(JellyfinClient(server, 'box', 'wrong'), 'jellyfin').search('song')


@pytest.mark.parametrize('name', ['subsonic', 'jellyfin'])
def test_without_the_server_the_known_list_stays(name, request):
    source = request.getfixturevalue(name)
    items = source.list_items(None)
    Handler.down = True
    source._items_at = -10_000.0
    assert source.list_items(None) == items
    asked = len(Handler.seen)
    with pytest.raises(OperationError):
        source.search('song')
    assert len(Handler.seen) == asked, 'a server that failed is not asked again right away'
    Handler.down = False
    source.refresh()
    assert source.search('song') and source.status()['reachable']


@pytest.mark.parametrize('name, cover', [('subsonic', 'al-1'), ('jellyfin', 'ja')])
def test_covers(name, cover, request):
    source = request.getfixturevalue(name)
    assert source.load_cover(cover) == (PNG, 'image/png')
    assert source.load_cover('gone') is None


def test_not_configured():
    source = MusicServerSource('jellyfin', 'Jellyfin')
    assert source.list_items(None) == [] and source.search('x') == []
    assert source.status()['configured'] is False
    with pytest.raises(OperationError, match='settings'):
        source.list_songs('', 'x', 'jellyfin:album:1')


@pytest.fixture
def box(server, tmp_path):
    coordinator = Mock()
    coordinator.playlistinfo.return_value = [{'file': 'jellyfin://j2'}]

    class TestPlayer(Player):
        def start(self, ctx):
            self._ctx = ctx
            self._coordinator = coordinator

        def ready(self):
            pass

        def stop(self):
            return []

    login = {'server_url': server, 'username': 'box'}
    cfg = ConfigHandler('test')
    cfg.config_dict({
        'library': {'path': str(tmp_path / 'library'), 'index': str(tmp_path / 'index.sqlite'),
                    'cover_cache': str(tmp_path / 'covers'), 'scan_on_startup': False, 'watch': False},
        'plugins': {'opensubsonic': dict(login), 'jellyfin': dict(login)}})
    manager = ModuleManager([Library, TestPlayer], cfg, EventBus(), strict=True,
                            plugins={'opensubsonic': lambda: OpenSubsonic, 'jellyfin': lambda: Jellyfin})
    for name in ('opensubsonic', 'jellyfin'):
        manager.secrets.set('plugins', name, 'password', value=PASSWORD)
    manager.load()
    manager.start()
    manager.ready()
    yield manager, coordinator
    manager.stop()


def test_in_the_library_and_the_player(box):
    manager, coordinator = box
    library, player = manager.handle('library'), manager.handle('player')
    assert {item.provider for item in library.invoke('list_items')} == {'opensubsonic', 'jellyfin'}
    assert {song.provider for song in library.invoke('search', 'song')} == {'opensubsonic', 'jellyfin'}
    assert library.invoke('search', 'song', 'local') == []

    player.invoke('play_album', 'Band', 'Loud', 'jellyfin:album:ja', 'jellyfin')
    coordinator.play_files.assert_called_once_with(['jellyfin://j1', 'jellyfin://j2'])
    player.invoke('play_single', 'jellyfin://j1', 'jellyfin')
    coordinator.play_single.assert_called_once_with('jellyfin://j1', None)
    with pytest.raises(OperationError):
        player.invoke('play_single', 'nothing://1', 'nothing')

    assert player.invoke('get_queue')[0].title == 'Song 2'
    assert player.instance._song_metadata('jellyfin://j2')['cover_url'] == '/api/v1/jellyfin/covers/ja'
