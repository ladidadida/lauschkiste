import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import MagicMock

import pytest

pytest.importorskip('lauschkiste_plugin_ard_sounds', reason="the ARD Sounds plugin is not installed")

from lauschkiste.content.podcasts.feed import FeedError
from lauschkiste_plugin_ard_sounds import ArdSounds
from lauschkiste_plugin_ard_sounds.client import ArdSounds as Client, show_id

ANSWERS = []
SEEN = []

PAGE = 'https://www.ardsounds.de/sendung/hoerspielklassiker-fuer-kinder/urn:ard:show:a98eaa600a311568/'


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        SEEN.append(json.loads(self.rfile.read(int(self.headers['Content-Length']))))
        data = json.dumps(ANSWERS.pop(0)).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)


@pytest.fixture
def client():
    ANSWERS.clear()
    SEEN.clear()
    httpd = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield Client(url=f'http://127.0.0.1:{httpd.server_port}/graphql')
    httpd.shutdown()


def image(name):
    return {'url1X1': f'https://img/{name}?w={{width}}'}


def episode(id, title, published, audios, is_published=True):
    return {'id': id, 'title': title, 'publishDate': published, 'duration': 3600, 'isPublished': is_published,
            'image': image(id), 'audios': audios}


SHOW = {'data': {'show': {'title': 'Hörspielklassiker für Kinder', 'image': image('show'), 'items': {'nodes': [
    episode('1', 'Next week', '2026-12-24T10:00:00+01:00',
            [{'url': 'https://a/1.mp3', 'mimeType': 'audio/mp3', 'allowDownload': False}], is_published=False),
    episode('2', 'Stream only', '2026-12-20T10:00:00+01:00',
            [{'url': 'https://a/2.mp4', 'mimeType': 'audio/aac', 'allowDownload': False},
             {'url': 'https://a/2.mp3', 'mimeType': 'audio/mp3', 'allowDownload': False}]),
    episode('3', 'Downloadable', '2026-12-21T09:30:00+01:00',
            [{'url': 'https://a/3.mp3', 'downloadUrl': 'https://dl/3.mp3', 'mimeType': 'audio/mp3',
              'allowDownload': True}]),
    episode('4', 'No audio', '2026-12-01T10:00:00+01:00', []),
]}}}}


@pytest.mark.parametrize('url, expected', [
    (PAGE, 'urn:ard:show:a98eaa600a311568'),
    ('https://www.ardaudiothek.de/sendung/kakadu/12345678/', '12345678'),
    ('https://www.ardsounds.de/sendung/urn:ard:show:ab12', 'urn:ard:show:ab12'),
    ('https://www.ardsounds.de/episode/x/urn:ard:episode:ab12/', None),
])
def test_show_id(url, expected):
    assert show_id(url) == expected


def test_handles_ard_pages_only():
    assert Client().handles(PAGE)
    assert Client().handles('https://ardaudiothek.de/sendung/x/1/')
    assert not Client().handles('https://example.org/feed.xml')
    assert not Client().handles('https://notardsounds.de/sendung/x/1/')


def test_fetch_a_show(client):
    ANSWERS.append(SHOW)
    feed = client.fetch(PAGE)
    assert SEEN[0]['variables']['id'] == 'urn:ard:show:a98eaa600a311568'
    assert (feed['title'], feed['image']) == ('Hörspielklassiker für Kinder', 'https://img/show?w=600')
    assert [(e['guid'], e['url'], e['downloadable'], e['published']) for e in feed['episodes']] == [
        ('ard:2', 'https://a/2.mp3', False, '2026-12-20T09:00:00+00:00'),
        ('ard:3', 'https://dl/3.mp3', True, '2026-12-21T08:30:00+00:00')]
    assert feed['episodes'][0]['image'] == 'https://img/2?w=600'
    assert feed['episodes'][0]['duration'] == 3600.0


def test_fetch_errors(client):
    with pytest.raises(FeedError, match='/sendung/'):
        client.fetch('https://www.ardsounds.de/episode/x/urn:ard:episode:1/')
    ANSWERS.append({'data': {'show': None}})
    with pytest.raises(FeedError, match='no show'):
        client.fetch(PAGE)
    ANSWERS.append({'errors': [{'message': 'broken'}]})
    with pytest.raises(FeedError, match='broken'):
        client.fetch(PAGE)


def test_search(client):
    ANSWERS.append({'data': {'search': {'programSets': {'nodes': [
        {'title': 'Kakadu', 'sharingUrl': 'https://www.ardsounds.de/sendung/kakadu/urn:ard:show:1/',
         'image': image('k'), 'publicationService': {'title': 'Deutschlandfunk Kultur'}}]}}}})
    assert client.search('Kakadu', 5) == [{'title': 'Kakadu',
                                           'feed_url': 'https://www.ardsounds.de/sendung/kakadu/urn:ard:show:1/',
                                           'author': 'Deutschlandfunk Kultur', 'image': 'https://img/k?w=600'}]
    assert SEEN[0]['variables'] == {'term': 'Kakadu', 'limit': 5}
    assert client.top(5) == []


def test_the_plugin_registers_the_feed_source_and_the_search_by_its_switch():
    values = {'search': True}
    ctx = MagicMock()
    ctx.config.get.side_effect = lambda key, default=None: values.get(key, default)
    plugin = ArdSounds()
    plugin.start(ctx)
    assert ctx.modules.podcasts.feeds.register.call_args.args[0] == 'ard_sounds'
    assert ctx.modules.podcasts.directories.register.call_count == 1
    values['search'] = False
    plugin.settings_changed({'search': False})
    assert ctx.modules.podcasts.directories.register.call_count == 1
    ctx.modules.podcasts.directories.unregister.assert_called_with('ard_sounds')
