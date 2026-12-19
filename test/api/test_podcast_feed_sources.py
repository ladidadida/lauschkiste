from unittest.mock import Mock

import pytest

import lauschkiste.content.cache.module
import lauschkiste.content.podcasts.module
from lauschkiste.content.podcasts.feed import FeedError


class Source:
    def __init__(self):
        self.fail = False

    def handles(self, url):
        return url.startswith('https://shows.example/')

    def fetch(self, url):
        if self.fail:
            raise RuntimeError('down')
        return {'title': 'Klassiker', 'image': None, 'episodes': [
            {'guid': 'a', 'title': 'Stream only', 'url': 'https://a/a.mp3', 'published': '2026-12-01T09:00:00+00:00',
             'duration': 60.0, 'image': None, 'downloadable': False},
            {'guid': 'b', 'title': 'Free', 'url': 'https://a/b.mp3', 'published': '2026-12-08T09:00:00+00:00',
             'duration': 60.0, 'image': None}]}


@pytest.fixture
def podcasts(api_client, mocked_player, tmp_path, monkeypatch):
    fetch = Mock(side_effect=FeedError('not a valid feed'))
    monkeypatch.setattr(lauschkiste.content.podcasts.module, 'fetch_feed', fetch)
    ctrl = Mock()
    ctrl.get_active_backend.return_value = 'local_audio'
    ctrl.playerstatus.return_value = {'state': 'stop'}
    config = {'podcasts': {'podcasts_file': str(tmp_path / 'podcasts.yaml'), 'cache_dir': str(tmp_path / 'feeds'),
                           'state_file': str(tmp_path / 'positions.json')},
              'cache': {'path': str(tmp_path / 'downloads')}}
    modules = [mocked_player(ctrl), lauschkiste.content.podcasts.module.Podcasts, lauschkiste.content.cache.module.Cache]
    with api_client(modules, config) as client:
        source = Source()
        client.modules.instance('podcasts').feeds.register('shows', source)
        yield client, source, fetch


def test_a_feed_source_reads_its_pages(podcasts):
    client, _, fetch = podcasts
    response = client.post('/api/v1/podcasts', json={'url': 'https://shows.example/klassiker'})
    assert response.status_code == 201
    assert response.json()['name'] == 'Klassiker'
    episodes = client.get('/api/v1/podcasts/klassiker/episodes').json()
    assert [(e['title'], e['downloadable']) for e in episodes] == [('Free', True), ('Stream only', False)]
    fetch.assert_not_called()
    assert client.post('/api/v1/podcasts', json={'url': 'https://example.org/feed.xml'}).status_code == 422
    fetch.assert_called_once()


def test_a_failing_source_is_an_invalid_feed(podcasts):
    client, source, _ = podcasts
    source.fail = True
    response = client.post('/api/v1/podcasts', json={'url': 'https://shows.example/klassiker'})
    assert response.status_code == 422
    assert 'down' in response.json()['error']['message']


def test_stream_only_episodes_are_not_downloaded(podcasts):
    client, _, _ = podcasts
    client.post('/api/v1/podcasts', json={'url': 'https://shows.example/klassiker'})
    item = next(e['item'] for e in client.get('/api/v1/podcasts/klassiker/episodes').json() if not e['downloadable'])
    response = client.post('/api/v1/cache/download', json={'source': 'podcasts', 'item': item})
    assert response.status_code == 403
    assert response.json()['error']['code'] == 'download_not_allowed'
