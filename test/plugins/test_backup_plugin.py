import io
import json
import tarfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace
from urllib.parse import unquote

import pytest

pytest.importorskip('lauschkiste_plugin_backup', reason="the backup plugin package is not installed")

import lauschkiste.common.paths as paths
from lauschkiste.contract import OperationError
from lauschkiste_plugin_backup import Backup, archive
from lauschkiste_plugin_backup.webdav import WebDavClient, folder_url

USER, PASSWORD = 'kid', 'app-pw'
PROPFIND_ITEM = ('<d:response><d:href>{href}</d:href><d:propstat><d:prop>{props}</d:prop></d:propstat></d:response>')


class FakeNextcloud(BaseHTTPRequestHandler):
    """Folders (paths ending in /) and files in memory; understands what the client uses."""
    files = {}
    folders = set()
    can_move = True
    full = False

    def log_message(self, *args):
        pass

    def reply(self, status, body=b'', headers=None):
        self.send_response(status)
        self.send_header('Content-Length', str(len(body)))
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def body(self):
        return self.rfile.read(int(self.headers.get('Content-Length') or 0))

    def path_(self):
        return unquote(self.path)

    def handle_any(self):  # noqa: C901
        import base64
        if self.headers.get('Authorization') != 'Basic ' + base64.b64encode(f'{USER}:{PASSWORD}'.encode()).decode():
            return self.reply(401)
        cls, path = type(self), self.path_()
        data = self.body()
        if self.command == 'PROPFIND':
            return self.propfind(path)
        if self.command == 'MKCOL':
            parent = path.rstrip('/').rsplit('/', 1)[0] + '/'
            if path in cls.folders:
                return self.reply(405)
            if parent not in cls.folders:
                return self.reply(409)
            cls.folders.add(path)
            return self.reply(201)
        if self.command == 'PUT':
            if cls.full:
                return self.reply(507)
            if path.rsplit('/', 1)[0] + '/' not in cls.folders:
                return self.reply(409)
            cls.files[path] = data
            return self.reply(201)
        if self.command == 'MOVE':
            if not cls.can_move:
                return self.reply(501)
            destination = unquote(self.headers['Destination']).split('//', 1)[1].split('/', 1)[1]
            cls.files['/' + destination] = cls.files.pop(path)
            return self.reply(201)
        if self.command == 'GET':
            return self.reply(200, cls.files[path]) if path in cls.files else self.reply(404)
        if self.command == 'DELETE':
            cls.files.pop(path, None)
            return self.reply(204)
        self.reply(405)

    def propfind(self, path):
        cls = type(self)
        if path not in cls.folders:
            return self.reply(404)
        items = [PROPFIND_ITEM.format(href=path, props='<d:resourcetype><d:collection/></d:resourcetype>')]
        if self.headers.get('Depth') == '1':
            for name, content in cls.files.items():
                if name.rsplit('/', 1)[0] + '/' == path:
                    items.append(PROPFIND_ITEM.format(
                        href=name.replace(' ', '%20'),
                        props=f'<d:getcontentlength>{len(content)}</d:getcontentlength>'
                              '<d:getlastmodified>Mon, 21 Dec 2026 10:00:00 GMT</d:getlastmodified>'))
        xml = '<?xml version="1.0"?><d:multistatus xmlns:d="DAV:">' + ''.join(items) + '</d:multistatus>'
        self.reply(207, xml.encode(), {'Content-Type': 'application/xml'})

    do_GET = do_PUT = do_DELETE = do_PROPFIND = do_MKCOL = do_MOVE = handle_any


@pytest.fixture
def server():
    FakeNextcloud.files, FakeNextcloud.can_move, FakeNextcloud.full = {}, True, False
    FakeNextcloud.folders = {'/', '/remote.php/', '/remote.php/dav/', '/remote.php/dav/files/',
                             f'/remote.php/dav/files/{USER}/'}
    httpd = ThreadingHTTPServer(('127.0.0.1', 0), FakeNextcloud)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{httpd.server_address[1]}'
    httpd.shutdown()
    httpd.server_close()


@pytest.fixture
def home(tmp_path):
    paths.set_home(tmp_path)
    (tmp_path / 'settings').mkdir()
    (tmp_path / 'settings' / 'lauschkiste.yaml').write_text('plugins: {backup: {folder: x}}\n')
    (tmp_path / 'settings' / 'cards.yaml').write_text('cards: {}\n')
    (tmp_path / 'settings' / 'secrets.yaml').write_text('plugins: {backup: {password: geheim}}\n')
    (tmp_path / 'settings' / 'library.sqlite').write_bytes(b'x')
    (tmp_path / 'settings' / 'local_audio_status.json').write_text('{}')
    (tmp_path / 'playlists' / 'kids').mkdir(parents=True)
    (tmp_path / 'playlists' / 'kids' / 'a.m3u').write_text('a.mp3\n')
    yield tmp_path
    paths.set_home(None)


class Config(dict):
    def get(self, key, default=None):
        return super().get(key, default)


def make_plugin(server_url, **settings):
    values = Config(server_url=server_url, username=USER, password=PASSWORD, folder='Lauschkiste/Box', keep_last=2,
                    verify_tls=True, schedule='off', webdav_url='')
    values.update(settings)
    plugin = Backup()
    published = []
    plugin._ctx = SimpleNamespace(config=values, publish=lambda spec, payload: published.append(payload))
    plugin.published = published
    return plugin


def test_archive_holds_config_cards_playlists_but_no_secrets(home):
    names = set(archive.collect(home))
    assert names == {'settings/lauschkiste.yaml', 'settings/cards.yaml', 'playlists/kids/a.m3u'}
    assert set(archive.read(archive.build(home))) == names


def test_restore_writes_files_and_keeps_a_copy_of_the_current_ones(home):
    data = archive.build(home)
    (home / 'settings' / 'cards.yaml').write_text('cards: {changed: 1}\n')
    (home / 'playlists' / 'kids' / 'a.m3u').unlink()
    restored = archive.restore(data, home)
    assert 'settings/cards.yaml' in restored
    assert (home / 'settings' / 'cards.yaml').read_text() == 'cards: {}\n'
    assert (home / 'playlists' / 'kids' / 'a.m3u').exists()
    assert (home / 'settings' / 'secrets.yaml').read_text().endswith('geheim}}\n')
    saved = list((home / 'backups').glob('pre-restore-*.tar.gz'))
    assert len(saved) == 1 and 'settings/cards.yaml' in archive.read(saved[0].read_bytes())


def test_restore_without_config_leaves_lauschkiste_yaml(home):
    data = archive.build(home)
    (home / 'settings' / 'lauschkiste.yaml').write_text('other: 1\n')
    archive.restore(data, home, config=False)
    assert (home / 'settings' / 'lauschkiste.yaml').read_text() == 'other: 1\n'


def tar_of(entries, manifest_files=None):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode='w:gz') as tar:
        manifest = json.dumps({'format': 1, 'files': manifest_files if manifest_files is not None else {}}).encode()
        for name, content in [('manifest.json', manifest)] + entries:
            info = tarfile.TarInfo(name)
            info.size = len(content)
            tar.addfile(info, io.BytesIO(content))
    return buffer.getvalue()


def test_malicious_or_broken_archives_are_refused(home):
    import hashlib
    digest = hashlib.sha256(b'x').hexdigest()
    for data in (b'not an archive',
                 tar_of([('../evil.yaml', b'x')], {'../evil.yaml': digest}),
                 tar_of([('/etc/passwd', b'x')], {'/etc/passwd': digest}),
                 tar_of([('settings/secrets.yaml', b'x')], {'settings/secrets.yaml': digest}),
                 tar_of([('settings/cards.yaml', b'x')], {'settings/cards.yaml': 'wrong'}),
                 tar_of([('settings/cards.yaml', b'x')], {})):
        with pytest.raises(OperationError):
            archive.restore(data, home)
    assert not (home.parent / 'evil.yaml').exists()


def test_nothing_is_written_when_one_file_does_not_parse(home):
    import hashlib
    good, bad = b'cards: {new: 1}\n', b'a: [unclosed'
    data = tar_of([('settings/cards.yaml', good), ('settings/radio.yaml', bad)],
                  {'settings/cards.yaml': hashlib.sha256(good).hexdigest(),
                   'settings/radio.yaml': hashlib.sha256(bad).hexdigest()})
    with pytest.raises(OperationError):
        archive.restore(data, home)
    assert (home / 'settings' / 'cards.yaml').read_text() == 'cards: {}\n'


def test_folder_url():
    assert folder_url('https://c.example.org/', 'a b', 'Lauschkiste/Box') == \
        'https://c.example.org/remote.php/dav/files/a%20b/Lauschkiste/Box/'
    assert folder_url('https://c.example.org/remote.php/dav/files/me', '', '') == \
        'https://c.example.org/remote.php/dav/files/me/'
    assert folder_url('', 'me', 'x', 'https://dav.example.org/share/') == 'https://dav.example.org/share/x/'
    assert folder_url('https://c.example.org', '', 'x') == ''
    # a WebDAV address of another server (ownCloud Infinite Scale space) is used as it is
    assert folder_url('https://c.example.org/dav/spaces/1$2/backups', 'me', 'Lauschkiste') == \
        'https://c.example.org/dav/spaces/1$2/backups/Lauschkiste/'
    assert folder_url('https://c.example.org/webdav', 'me', 'x') == 'https://c.example.org/webdav/x/'


def test_backup_list_prune_and_delete_on_the_server(home, server):
    plugin = make_plugin(server)
    plugin.check_connection()
    assert f'/remote.php/dav/files/{USER}/Lauschkiste/Box/' in FakeNextcloud.folders
    names = []
    for stamp in ('20261220T100000Z', '20261221T100000Z', '20261222T100000Z'):
        old = archive.archive_name
        archive.archive_name = lambda stamp=stamp: f'lauschkiste-{archive.host_name()}-{stamp}.tar.gz'
        try:
            names.append(plugin.backup_now().name)
        finally:
            archive.archive_name = old
    listed = plugin.list_backups()
    assert [info.name for info in listed] == names[:0:-1]
    assert all(info.own and info.size > 0 for info in listed)
    assert not any(path.endswith('.part') for path in FakeNextcloud.files)
    assert plugin.status().last_name == names[-1] and plugin.status().last_error is None
    assert [payload.ok for payload in plugin.published] == [True] * 3
    assert set(archive.read(WebDavClient(plugin._url(), USER, PASSWORD).get(names[-1]))) == set(archive.collect(home))


def test_upload_works_on_a_server_that_cannot_move(home, server):
    FakeNextcloud.can_move = False
    plugin = make_plugin(server)
    name = plugin.backup_now().name
    assert [info.name for info in plugin.list_backups()] == [name]


def test_failures_are_reported(home, server):
    with pytest.raises(OperationError) as error:
        make_plugin(server, password='wrong').check_connection()
    assert error.value.code == 'webdav_failed' and 'app password' in error.value.message

    FakeNextcloud.full = True
    plugin = make_plugin(server)
    with pytest.raises(OperationError) as error:
        plugin.backup_now()
    assert 'storage' in error.value.message
    assert plugin.status().last_error and plugin.published[-1].ok is False
    assert not any(path.endswith('.part') for path in FakeNextcloud.files)

    with pytest.raises(OperationError) as error:
        make_plugin('').backup_now()
    assert error.value.code == 'backup_not_configured'


def test_schedule(home, server):
    plugin = make_plugin(server, schedule='daily')
    assert plugin._due(now=1_000_000)
    plugin._state = {'last_success': '2026-12-21T10:00:00+00:00'}
    from datetime import datetime
    base = datetime.fromisoformat('2026-12-21T10:00:00+00:00').timestamp()
    assert not plugin._due(now=base + 3600)
    assert plugin._due(now=base + 86400 + 1)
    plugin._state['last_attempt'] = '2026-12-22T09:59:00+00:00'
    assert not plugin._due(now=datetime.fromisoformat('2026-12-22T10:00:00+00:00').timestamp())
    assert not make_plugin(server, schedule='off')._due()


def test_restore_name_is_checked():
    for name in ('../x.tar.gz', 'other.tar.gz', 'lauschkiste-a/b.tar.gz', ''):
        with pytest.raises(OperationError):
            archive.check_name(name)
