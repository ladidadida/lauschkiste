from unittest.mock import Mock

import pytest

import lauschkiste.modules.cache.module
import lauschkiste.modules.podcasts.module
import lauschkiste.common.continue_listening
from lauschkiste.modules.podcasts.feed import FeedError, parse_feed

RSS = b'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd">
  <channel>
    <title>Kakadu</title>
    <itunes:image href="https://example.org/kakadu.jpg"/>
    <item>
      <title>Older</title>
      <guid>ep-1</guid>
      <pubDate>Mon, 01 Sep 2026 07:00:00 +0200</pubDate>
      <itunes:duration>12:30</itunes:duration>
      <enclosure url="https://example.org/1.mp3" type="audio/mpeg" length="1"/>
    </item>
    <item>
      <title>Newer</title>
      <guid>ep-2</guid>
      <pubDate>Mon, 08 Sep 2026 07:00:00 +0200</pubDate>
      <itunes:duration>1:00:05</itunes:duration>
      <enclosure url="https://example.org/2.mp3" type="audio/mpeg" length="1"/>
    </item>
    <item><title>No audio</title></item>
  </channel>
</rss>'''

ATOM = b'''<feed xmlns="http://www.w3.org/2005/Atom"><title>Atom cast</title>
<entry><id>a1</id><title>One</title><published>2026-09-01T10:00:00Z</published>
<link rel="enclosure" href="https://example.org/a1.ogg"/></entry></feed>'''


def test_parse_rss():
    feed = parse_feed(RSS)
    assert (feed['title'], feed['image']) == ('Kakadu', 'https://example.org/kakadu.jpg')
    assert [(e['title'], e['url'], e['duration']) for e in feed['episodes']] == [
        ('Newer', 'https://example.org/2.mp3', 3605.0), ('Older', 'https://example.org/1.mp3', 750.0)]
    assert feed['episodes'][0]['published'] == '2026-09-08T05:00:00+00:00'
    assert len(feed['episodes'][0]['id']) == 12


def test_parse_atom():
    feed = parse_feed(ATOM)
    assert feed['title'] == 'Atom cast'
    assert [e['url'] for e in feed['episodes']] == ['https://example.org/a1.ogg']


@pytest.mark.parametrize('content', [b'not xml', b'<html><body/></html>'])
def test_parse_rejects_non_feeds(content):
    with pytest.raises(FeedError):
        parse_feed(content)


@pytest.fixture
def podcasts(api_client, mocked_player, tmp_path, monkeypatch):
    monkeypatch.setattr(lauschkiste.common.continue_listening, 'ACTIVATION_GRACE_SEC', 0)
    fetch = Mock(side_effect=lambda url: parse_feed(RSS))
    monkeypatch.setattr(lauschkiste.modules.podcasts.module, 'fetch_feed', fetch)
    ctrl = Mock()
    ctrl.get_active_backend.return_value = 'local_audio'
    ctrl.playerstatus.return_value = {'state': 'stop'}
    config = {'podcasts': {'podcasts_file': str(tmp_path / 'podcasts.yaml'), 'cache_dir': str(tmp_path / 'cache'),
                           'state_file': str(tmp_path / 'positions.json'), 'save_interval_sec': 0}}
    modules = [mocked_player(ctrl), lauschkiste.modules.podcasts.module.Podcasts, lauschkiste.modules.cache.module.Cache]
    with api_client(modules, config) as client:
        yield client, ctrl, fetch, tmp_path


def test_subscribe_list_rename_delete(podcasts):
    client, _, _, tmp_path = podcasts
    response = client.post('/api/v1/podcasts', json={'url': 'https://example.org/feed.xml'})
    assert response.status_code == 201
    podcast = response.json()
    assert (podcast['id'], podcast['name'], podcast['episodes'], podcast['unheard']) == ('kakadu', 'Kakadu', 2, 2)
    assert podcast['image'] == 'https://example.org/kakadu.jpg'
    assert (tmp_path / 'cache' / 'kakadu.json').exists()

    assert client.put('/api/v1/podcasts/kakadu', json={'name': 'Kinder'}).json()['name'] == 'Kinder'
    assert [p['name'] for p in client.get('/api/v1/podcasts').json()] == ['Kinder']
    assert client.delete('/api/v1/podcasts/kakadu').status_code == 204
    assert client.get('/api/v1/podcasts').json() == []
    assert not (tmp_path / 'cache' / 'kakadu.json').exists()


def test_invalid_feeds_are_rejected(podcasts):
    client, _, fetch, _ = podcasts
    assert client.post('/api/v1/podcasts', json={'url': 'ftp://example.org/x'}).status_code == 422
    fetch.side_effect = FeedError('neither an RSS nor an Atom feed')
    assert client.post('/api/v1/podcasts', json={'url': 'https://example.org/page'}).status_code == 422


def test_episodes_use_the_cache_until_stale(podcasts):
    client, _, fetch, _ = podcasts
    client.post('/api/v1/podcasts', json={'url': 'https://example.org/feed.xml'})
    fetch.reset_mock()
    episodes = client.get('/api/v1/podcasts/kakadu/episodes').json()
    assert [e['title'] for e in episodes] == ['Newer', 'Older']
    fetch.assert_not_called()
    client.post('/api/v1/podcasts/refresh', json={})
    fetch.assert_called_once()


def test_stale_feed_falls_back_to_cache(podcasts):
    client, _, fetch, _ = podcasts
    client.post('/api/v1/podcasts', json={'url': 'https://example.org/feed.xml'})
    fetch.side_effect = FeedError('offline')
    assert client.post('/api/v1/podcasts/refresh', json={'podcast': 'kakadu'}).status_code == 204
    assert len(client.get('/api/v1/podcasts/kakadu/episodes').json()) == 2


def test_play_newest_unheard_then_continue(podcasts):
    client, ctrl, _, _ = podcasts
    client.post('/api/v1/podcasts', json={'url': 'https://example.org/feed.xml'})
    newer, older = [e['id'] for e in client.get('/api/v1/podcasts/kakadu/episodes').json()]

    assert client.post('/api/v1/podcasts/play', json={'podcast': 'kakadu'}).status_code == 204
    ctrl.play_files.assert_called_once_with(['https://example.org/2.mp3'], 0, 0.0, True)
    ctrl.playerstatus.return_value = {'state': 'play', 'file': 'https://example.org/2.mp3', 'song': '0'}
    assert client.get('/api/v1/player/status').json()['context'] == {
        'kind': 'podcast', 'title': 'Kakadu: Newer', 'action': 'podcasts.play',
        'args': {'podcast': 'kakadu', 'episode': newer}, 'image': 'https://example.org/kakadu.jpg',
        'cover': None, 'titles': {}}
    ctrl.playerstatus.return_value = {'state': 'stop'}

    client.post('/api/v1/podcasts/set_heard', json={'podcast': 'kakadu', 'episode': newer})
    ctrl.play_files.reset_mock()
    client.post('/api/v1/podcasts/play', json={'podcast': 'kakadu'})
    ctrl.play_files.assert_called_once_with(['https://example.org/1.mp3'], 0, 0.0, True)

    bus = client.modules.instance('podcasts')._ctx._bus
    bus.publish('player.status', {'state': 'pause', 'file': 'https://example.org/1.mp3', 'elapsed': '300',
                                  'duration': '750'})
    episodes = {e['id']: e for e in client.get('/api/v1/podcasts/kakadu/episodes').json()}
    assert episodes[older]['elapsed'] == 300.0 and episodes[newer]['heard']
    assert client.get('/api/v1/podcasts').json()[0]['unheard'] == 1

    ctrl.play_files.reset_mock()
    bus.publish('player.status', {'state': 'play', 'file': 'music/other.mp3'})
    client.post('/api/v1/podcasts/play', json={'podcast': 'kakadu', 'episode': older})
    ctrl.play_files.assert_called_once_with(['https://example.org/1.mp3'], 0, 290.0, True)


def test_unknown_podcast_or_episode(podcasts):
    client, _, _, _ = podcasts
    assert client.post('/api/v1/podcasts/play', json={'podcast': 'nope'}).status_code == 404
    client.post('/api/v1/podcasts', json={'url': 'https://example.org/feed.xml'})
    assert client.post('/api/v1/podcasts/play', json={'podcast': 'kakadu', 'episode': 'x'}).status_code == 404


def test_a_podcast_can_be_taken_off_the_continue_list_until_something_changes(podcasts):
    client, _, fetch, _ = podcasts
    client.post('/api/v1/podcasts', json={'url': 'https://example.org/feed.xml'})
    newer, older = [e['id'] for e in client.get('/api/v1/podcasts/kakadu/episodes').json()]
    assert client.get('/api/v1/podcasts').json()[0]['hidden'] is False
    assert client.post('/api/v1/podcasts/hide_from_continue', json={'podcast': 'kakadu'}).status_code == 204
    assert client.get('/api/v1/podcasts').json()[0]['hidden'] is True
    client.post('/api/v1/podcasts/set_heard', json={'podcast': 'kakadu', 'episode': newer})
    assert client.get('/api/v1/podcasts').json()[0]['hidden'] is False


THREE = RSS.replace(b'<item><title>No audio</title></item>', b"""<item><title>Oldest</title><guid>ep-0</guid>
<pubDate>Mon, 25 Aug 2026 07:00:00 +0200</pubDate>
<enclosure url="https://example.org/0.mp3" type="audio/mpeg" length="1"/></item>""")


def end_of(client, ctrl, url, ended='1'):
    """The episode at ``url`` plays its last seconds and stops."""
    module = client.modules.instance('podcasts')
    bus = module._ctx._bus
    bus.publish('player.status', {'state': 'play', 'file': url, 'elapsed': '745', 'duration': '750'})
    ctrl.play_files.reset_mock()
    ctrl.playerstatus.return_value = {'state': 'stop', 'file': url, 'ended': ended}
    bus.publish('player.status', {'state': 'stop', 'file': url, 'elapsed': '0', 'ended': ended == '1'})
    module._resume._worker.submit(lambda: None).result(timeout=5)


def subscribe_three(client, fetch, after_episode):
    fetch.side_effect = lambda url: parse_feed(THREE)
    client.post('/api/v1/podcasts', json={'url': 'https://example.org/feed.xml'})
    response = client.post('/api/v1/podcasts/set_after_episode',
                           json={'podcast': 'kakadu', 'after_episode': after_episode})
    assert response.status_code == 204
    assert client.get('/api/v1/podcasts').json()[0]['after_episode'] == after_episode
    return {e['title']: e['id'] for e in client.get('/api/v1/podcasts/kakadu/episodes').json()}


@pytest.mark.parametrize('after_episode, following', [
    ('newer', 'https://example.org/2.mp3'), ('older', 'https://example.org/0.mp3'), ('stop', None)])
def test_after_an_episode_the_next_one_plays_if_wanted(podcasts, after_episode, following):
    client, ctrl, fetch, _ = podcasts
    ids = subscribe_three(client, fetch, after_episode)
    client.post('/api/v1/podcasts/play', json={'podcast': 'kakadu', 'episode': ids['Older']})
    end_of(client, ctrl, 'https://example.org/1.mp3')
    if following:
        ctrl.play_files.assert_called_once_with([following], 0, 0.0, True)
        end_of(client, ctrl, following)
    ctrl.play_files.assert_not_called()


def test_heard_episodes_are_skipped_when_going_on(podcasts):
    client, ctrl, fetch, _ = podcasts
    ids = subscribe_three(client, fetch, 'older')
    client.post('/api/v1/podcasts/set_heard', json={'podcast': 'kakadu', 'episode': ids['Older']})
    client.post('/api/v1/podcasts/play', json={'podcast': 'kakadu', 'episode': ids['Newer']})
    end_of(client, ctrl, 'https://example.org/2.mp3')
    ctrl.play_files.assert_called_once_with(['https://example.org/0.mp3'], 0, 0.0, True)


def test_a_stop_near_the_end_or_the_sleep_timer_does_not_go_on(podcasts):
    client, ctrl, fetch, _ = podcasts
    ids = subscribe_three(client, fetch, 'older')
    client.post('/api/v1/podcasts/play', json={'podcast': 'kakadu', 'episode': ids['Newer']})
    end_of(client, ctrl, 'https://example.org/2.mp3', ended='0')
    ctrl.play_files.assert_not_called()
    episodes = {e['title']: e for e in client.get('/api/v1/podcasts/kakadu/episodes').json()}
    assert episodes['Newer']['heard']


def test_renaming_keeps_what_plays_after_an_episode(podcasts):
    client, _, fetch, _ = podcasts
    subscribe_three(client, fetch, 'newer')
    assert client.put('/api/v1/podcasts/kakadu', json={'name': 'Kinder'}).json()['after_episode'] == 'newer'
    for podcast, after_episode, status in [('kakadu', 'x', 422), ('nope', 'newer', 404)]:
        assert client.post('/api/v1/podcasts/set_after_episode',
                           json={'podcast': podcast, 'after_episode': after_episode}).status_code == status


@pytest.mark.parametrize('after_episode, first, following', [
    ('newer', 'https://example.org/0.mp3', 'https://example.org/1.mp3'),
    ('older', 'https://example.org/2.mp3', 'https://example.org/1.mp3'),
    ('stop', 'https://example.org/2.mp3', None)])
def test_a_card_brings_what_plays_after_an_episode(podcasts, after_episode, first, following):
    client, ctrl, fetch, _ = podcasts
    subscribe_three(client, fetch, 'older' if after_episode == 'stop' else 'stop')
    client.post('/api/v1/podcasts/play', json={'podcast': 'kakadu', 'after_episode': after_episode})
    ctrl.play_files.assert_called_once_with([first], 0, 0.0, True)
    assert client.get('/api/v1/podcasts').json()[0]['after_episode'] == after_episode
    end_of(client, ctrl, first)
    if following:
        ctrl.play_files.assert_called_once_with([following], 0, 0.0, True)
    else:
        ctrl.play_files.assert_not_called()


def test_a_card_with_an_episode_plays_it_and_goes_on_from_there(podcasts):
    client, ctrl, fetch, _ = podcasts
    ids = subscribe_three(client, fetch, 'stop')
    client.post('/api/v1/podcasts/play', json={'podcast': 'kakadu', 'episode': ids['Older'], 'after_episode': 'newer'})
    ctrl.play_files.assert_called_once_with(['https://example.org/1.mp3'], 0, 0.0, True)
    end_of(client, ctrl, 'https://example.org/1.mp3')
    ctrl.play_files.assert_called_once_with(['https://example.org/2.mp3'], 0, 0.0, True)


def test_without_an_episode_the_newest_starts_whatever_the_podcast_remembers(podcasts):
    client, ctrl, fetch, _ = podcasts
    subscribe_three(client, fetch, 'newer')
    client.post('/api/v1/podcasts/play', json={'podcast': 'kakadu'})
    ctrl.play_files.assert_called_once_with(['https://example.org/2.mp3'], 0, 0.0, True)
