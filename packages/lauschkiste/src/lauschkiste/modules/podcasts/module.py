"""The podcasts core module: podcast feeds, episodes streamed and continued where they stopped.

Subscribed podcasts are kept in ``podcasts.podcasts_file``, the episodes of each feed are cached in
``podcasts.cache_dir`` and fetched again when older than ``refresh_minutes``. The position is kept
per episode; an episode played to the end counts as heard.
"""

import logging
import re
import threading
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

from lauschkiste.common import search_services
import lauschkiste.common.paths
import lauschkiste.common.statefile as statefile
from lauschkiste.modules.cache import CacheFile, CachePlan
from lauschkiste.common.continue_hidden import Dismissed
from lauschkiste.framework import CoreModule, OperationError, action, event, extension_point, query
from lauschkiste.modules.podcasts.feed import FeedError, fetch_feed, finish_feed
from lauschkiste.modules.podcasts.models import (
    AfterEpisode, DirectoryInfo, Episode, ImportResult, Opml, Podcast, PodcastDirectory, PodcastFeedSource, PodcastHit,
    PodcastSettings, PodcastsChanged, SearchResult,
)
from lauschkiste.modules.podcasts.opml import normalize_url, parse_opml, render_opml
from lauschkiste.common.continue_listening import ResumeTracker

logger = logging.getLogger('lauschkiste.podcasts')

DEFAULT_PODCASTS_FILE = 'settings/podcasts.yaml'
DEFAULT_STATE_FILE = 'settings/podcast_positions.json'
DEFAULT_CACHE_DIR = 'cache/podcasts'
DEFAULT_HIDDEN_FILE = 'settings/podcasts_hidden.json'


SOURCE = 'podcasts'


def cache_item(podcast: str, episode: str) -> str:
    return f'{podcast}~{episode}'


class EpisodeProvider:
    """``cache.providers`` entry ``podcasts``: an episode is the file of its feed entry."""

    def __init__(self, module):
        self._module = module

    def plan(self, item: str) -> CachePlan:
        podcast, _, episode = item.partition('~')
        found = next((e for e in self._module._feed(podcast).get('episodes') or [] if e['id'] == episode), None)
        if found is None:
            raise OperationError(404, 'unknown_episode', f"Podcast '{podcast}' has no episode '{episode}'")
        if not found.get('downloadable', True):
            raise OperationError(403, 'download_not_allowed', f"'{found['title']}' may only be streamed")
        extension = Path(urlparse(found['url']).path).suffix.lower()
        name = self._module._get(podcast).get('name') or podcast
        return CachePlan(title=f"{name}: {found['title']}", files=[CacheFile(
            name=f"episode{extension if extension in ('.mp3', '.m4a', '.ogg', '.opus', '.aac', '.wav') else '.mp3'}",
            url=found['url'], duration=found.get('duration'))])

    def version(self, item: str):
        return None

    def removable(self, item: str) -> bool:
        podcast, _, episode = item.partition('~')
        return bool(self._module._resume.entries().get(f'{podcast}/{episode}', {}).get('finished'))


def _check_url(url: str) -> str:
    url = url.strip()
    parsed = urlparse(url)
    if parsed.scheme not in ('http', 'https') or not parsed.netloc:
        raise OperationError(422, 'invalid_url', f"The feed URL must be an http(s) URL, got '{url}'")
    return url


def _slug(name: str) -> str:
    text = unicodedata.normalize('NFKD', name.replace('ß', 'ss')).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-') or 'podcast'


class Podcasts(CoreModule):
    """Podcasts: subscribe to feeds, play episodes and continue them."""

    name = 'podcasts'
    interface_version = '4.3'
    concurrency = 'threadsafe'
    requires = ('player', 'cache')
    settings = PodcastSettings

    changed = event('changed', PodcastsChanged)
    directories = extension_point('directories', PodcastDirectory)
    feeds = extension_point('feeds', PodcastFeedSource)

    def __init__(self):
        self._ctx: Any = None
        self._lock = threading.Lock()
        self._fetch_lock = threading.Lock()
        self._path = Path(DEFAULT_PODCASTS_FILE)
        self._cache_dir = Path(DEFAULT_CACHE_DIR)
        self._podcasts: Dict[str, Dict[str, Any]] = {}
        self._feeds: Dict[str, Dict[str, Any]] = {}
        self._refresh_sec = 3600.0
        self._max_episodes = 100
        self._resume: Any = None
        self._dismissed: Any = None

    def start(self, ctx) -> None:
        self._ctx = ctx
        self._path = lauschkiste.common.paths.resolve(ctx.config.get('podcasts_file', default=DEFAULT_PODCASTS_FILE))
        self._cache_dir = lauschkiste.common.paths.resolve(ctx.config.get('cache_dir', default=DEFAULT_CACHE_DIR))
        self._refresh_sec = float(ctx.config.get('refresh_minutes', default=60)) * 60
        self._max_episodes = int(ctx.config.get('max_episodes', default=100))
        podcasts = statefile.read_yaml(self._path).get('podcasts') or {}
        self._podcasts = {str(key): dict(value) for key, value in podcasts.items()
                          if isinstance(value, dict) and value.get('url')} if isinstance(podcasts, dict) else {}
        for key in self._podcasts:
            self._feeds[key] = statefile.read_json(self._cache_file(key))
        self._resume = ResumeTracker(
            ctx, lauschkiste.common.paths.resolve(ctx.config.get('state_file', default=DEFAULT_STATE_FILE)),
            rewind_sec=float(ctx.config.get('rewind_sec', default=10)),
            save_interval_sec=float(ctx.config.get('save_interval_sec', default=10)),
            on_ended=self._play_next)
        self._resume.start()
        self._dismissed = Dismissed(lauschkiste.common.paths.resolve(DEFAULT_HIDDEN_FILE))
        ctx.modules.cache.providers.register(SOURCE, EpisodeProvider(self))

    def ready(self) -> None:
        self._publish()

    def stop(self):
        self._resume.stop()
        return []

    def settings_changed(self, changed):
        if 'refresh_minutes' in changed:
            self._refresh_sec = float(changed['refresh_minutes']) * 60
        if 'max_episodes' in changed:
            self._max_episodes = int(changed['max_episodes'])
        if 'rewind_sec' in changed:
            self._resume.configure(float(changed['rewind_sec']))
        return True

    # -- storage --------------------------------------------------------------------------------

    def _cache_file(self, podcast: str) -> Path:
        return self._cache_dir / f'{podcast}.json'

    def _store(self) -> None:
        with self._lock:
            data = {'podcasts': {key: {k: v for k, v in value.items() if v is not None}
                                 for key, value in self._podcasts.items()}}
        try:
            statefile.write_yaml(self._path, data)
        except OSError as error:
            raise OperationError(500, 'not_saved', f"Could not save the podcasts: {error}") from None

    def _load(self, url: str) -> Dict[str, Any]:
        """The feed at ``url``, read by the first feed source that knows the page, else as RSS or Atom."""
        source = next((item for _, item in self.feeds.items() if item.handles(url)), None)
        if source is None:
            return fetch_feed(url)
        try:
            return finish_feed(source.fetch(url))
        except FeedError:
            raise
        except Exception as error:
            logger.exception(f"Reading '{url}' failed")
            raise FeedError(f'could not read {url}: {error}') from None

    def _fetch(self, podcast: str, url: str) -> Dict[str, Any]:
        """Fetch a feed and cache its episodes."""
        feed = self._load(url)
        feed['episodes'] = feed['episodes'][:self._max_episodes]
        feed['fetched_at'] = time.time()
        with self._lock:
            if podcast in self._podcasts:
                self._feeds[podcast] = feed
                self._podcasts[podcast]['image'] = self._podcasts[podcast].get('image') or feed.get('image')
        try:
            statefile.write_json(self._cache_file(podcast), feed)
        except OSError as error:
            logger.warning(f"Could not cache the episodes of '{podcast}': {error}")
        return feed

    def _feed(self, podcast: str, refresh: bool = False) -> Dict[str, Any]:
        """The cached feed, fetched again when stale; the cache is used when fetching fails."""
        entry = self._get(podcast)
        with self._lock:
            feed = self._feeds.get(podcast) or {}
        if refresh or time.time() - float(feed.get('fetched_at') or 0) > self._refresh_sec:
            with self._fetch_lock:
                try:
                    feed = self._fetch(podcast, entry['url'])
                except FeedError as error:
                    if not feed.get('episodes'):
                        raise OperationError(502, 'feed_unavailable', f"Podcast '{podcast}': {error}") from None
                    logger.warning(f"Podcast '{podcast}': {error}; using the cached episodes")
        return feed

    # -- helpers --------------------------------------------------------------------------------

    def _get(self, podcast: str) -> Dict[str, Any]:
        with self._lock:
            entry = self._podcasts.get(podcast)
            if entry is None:
                raise OperationError(404, 'unknown_podcast', f"Unknown podcast '{podcast}'")
            return dict(entry)

    def _episodes(self, podcast: str, feed: Dict[str, Any]) -> List[Episode]:
        positions = self._resume.entries()
        cached = {entry.item for entry in self._ctx.modules.cache.cached(SOURCE)}
        result = []
        for data in feed.get('episodes') or []:
            position = positions.get(f"{podcast}/{data['id']}", {})
            heard = bool(position.get('finished'))
            elapsed = float(position.get('elapsed') or 0) if not heard else 0.0
            item = cache_item(podcast, data['id'])
            result.append(Episode(**data, item=item, availability='cached' if item in cached else 'stream',
                                  elapsed=elapsed, heard=heard))
        return result

    def _podcast(self, key: str) -> Podcast:
        entry = self._get(key)
        with self._lock:
            feed = dict(self._feeds.get(key) or {})
        episodes = self._episodes(key, feed)
        fetched_at = feed.get('fetched_at')
        unheard = [episode for episode in episodes if not episode.heard]
        return Podcast(id=key, name=entry.get('name') or key, url=entry['url'], image=entry.get('image'),
                       episodes=len(episodes), unheard=len(unheard),
                       updated_at=datetime.fromtimestamp(fetched_at, timezone.utc).isoformat() if fetched_at else None,
                       hidden=self._dismissed.is_hidden(key, self._continue_marker(unheard)),
                       after_episode=self._after_episode(entry))

    @staticmethod
    def _after_episode(entry: Dict[str, Any]) -> AfterEpisode:
        value = entry.get('after_episode')
        return value if value in ('newer', 'older') else 'stop'

    @staticmethod
    def _continue_marker(unheard: List[Episode]) -> str:
        return f"{len(unheard)}:{unheard[0].id if unheard else ''}"

    def _list(self) -> List[Podcast]:
        with self._lock:
            keys = list(self._podcasts)
        return sorted((self._podcast(key) for key in keys), key=lambda podcast: podcast.name.casefold())

    def _publish(self) -> None:
        self._ctx.publish(self.changed, PodcastsChanged(podcasts=self._list()))

    # -- operations -----------------------------------------------------------------------------

    @query(path='/')
    def list_podcasts(self) -> List[Podcast]:
        """All podcasts, by name, with the number of (unheard) episodes."""
        return self._list()

    @query(path='/{podcast}/episodes')
    def list_episodes(self, podcast: str) -> List[Episode]:
        """Episodes of a podcast, newest first (the feed is fetched again when stale)."""
        return self._episodes(podcast, self._feed(podcast))

    @action(path='/', status_code=201)
    def add_podcast(self, url: str, name: Optional[str] = None) -> Podcast:
        """Subscribe to a feed; the name defaults to the feed's title."""
        url = _check_url(url)
        try:
            feed = self._load(url)
        except FeedError as error:
            raise OperationError(422, 'invalid_feed', str(error)) from None
        name = str((name or '').strip() or feed.get('title') or url)
        with self._lock:
            base = _slug(name)
            key, number = base, 2
            while key in self._podcasts:
                key, number = f'{base}-{number}', number + 1
            self._podcasts[key] = {'name': name, 'url': url}
        self._store()
        with self._fetch_lock:
            try:
                self._fetch(key, url)
            except FeedError as error:
                logger.warning(f"Podcast '{key}': {error}")
        self._store()
        self._publish()
        return self._podcast(key)

    @action(method='PUT', path='/{podcast}')
    def update_podcast(self, podcast: str, name: str) -> Podcast:
        """Rename a podcast."""
        self._get(podcast)
        if not name.strip():
            raise OperationError(422, 'invalid_name', 'A podcast needs a name')
        with self._lock:
            self._podcasts[podcast]['name'] = name.strip()
        self._store()
        self._publish()
        return self._podcast(podcast)

    @action(method='DELETE', path='/{podcast}')
    def delete_podcast(self, podcast: str) -> None:
        """Unsubscribe from a podcast. Cards playing it stop working."""
        self._get(podcast)
        with self._lock:
            self._podcasts.pop(podcast, None)
            self._feeds.pop(podcast, None)
        self._store()
        self._cache_file(podcast).unlink(missing_ok=True)
        for entry in self._ctx.modules.cache.cached(SOURCE):
            if entry.item.startswith(f'{podcast}~'):
                self._ctx.modules.cache.remove(SOURCE, entry.item)
        self._publish()

    @action(path='/refresh')
    def refresh(self, podcast: Optional[str] = None) -> None:
        """Fetch the episodes of one podcast, or of all."""
        with self._lock:
            keys = [podcast] if podcast else list(self._podcasts)
        failed = []
        for key in keys:
            try:
                self._feed(key, refresh=True)
            except OperationError as error:
                if podcast:
                    raise
                failed.append(f'{key}: {error.message}')
        self._store()
        self._publish()
        if failed:
            logger.warning(f"Could not refresh: {'; '.join(failed)}")

    # -- finding, importing and exporting podcasts -----------------------------------------------

    def _subscribed_urls(self) -> set:
        with self._lock:
            return {normalize_url(entry['url']) for entry in self._podcasts.values()}

    def _ask(self, directory: Optional[str], call) -> SearchResult:
        """Ask the directories (one, or all in parallel); one failing leaves the others."""
        answers, errors = search_services.ask(self.directories.items(), directory, call, 'podcast')
        subscribed = self._subscribed_urls()
        rows = search_services.interleave(answers, lambda row: normalize_url(row['feed_url']),
                                      lambda row: bool(row.get('title') and row.get('feed_url')))
        hits = [PodcastHit(**{k: v for k, v in row.items() if k in PodcastHit.model_fields},
                           subscribed=normalize_url(row['feed_url']) in subscribed) for row in rows]
        return SearchResult(hits=hits, errors=errors)

    @query(path='/directories')
    def list_directories(self) -> List[DirectoryInfo]:
        """The places podcasts can be searched in (added by plugins)."""
        return [DirectoryInfo(id=key, label=getattr(item, 'label', key)) for key, item in self.directories.items()]

    @query(path='/search')
    def search(self, term: str, directory: Optional[str] = None, limit: int = 20) -> SearchResult:
        """Search the directories for podcasts."""
        term = term.strip()
        if not term:
            return SearchResult(hits=[])
        return self._ask(directory, lambda item: item.search(term, max(1, min(limit, 50))))

    @query(path='/top')
    def top(self, directory: Optional[str] = None, limit: int = 20) -> SearchResult:
        """Popular podcasts of the directories."""
        return self._ask(directory, lambda item: item.top(max(1, min(limit, 50))))

    @action(path='/import_opml')
    def import_opml(self, content: str) -> ImportResult:
        """Subscribe to all feeds of an OPML file (for example exported by AntennaPod). The episodes
        are fetched in the background."""
        try:
            feeds = parse_opml(content)
        except ValueError as error:
            raise OperationError(422, 'invalid_opml', str(error)) from None
        added, known, skipped, invalid, new_keys = [], self._subscribed_urls(), 0, 0, []
        with self._lock:
            for feed in feeds:
                try:
                    url = _check_url(feed['url'])
                except OperationError:
                    invalid += 1
                    continue
                if normalize_url(url) in known:
                    skipped += 1
                    continue
                known.add(normalize_url(url))
                name = feed['title'] or url
                base = _slug(name)
                key, number = base, 2
                while key in self._podcasts:
                    key, number = f'{base}-{number}', number + 1
                self._podcasts[key] = {'name': name, 'url': url}
                added.append(name)
                new_keys.append(key)
        if new_keys:
            self._store()
            self._publish()
            self._ctx.executor('feeds').submit(self._fetch_new, new_keys)
        return ImportResult(added=added, already_subscribed=skipped, invalid=invalid)

    def _fetch_new(self, keys: List[str]) -> None:
        for key in keys:
            try:
                self._feed(key, refresh=True)
            except OperationError as error:
                logger.warning(f"Podcast '{key}': {error.message}")
            except Exception:
                logger.exception(f"Podcast '{key}' could not be fetched")
        self._store()
        self._publish()

    @query(path='/export_opml')
    def export_opml(self) -> Opml:
        """The subscriptions as an OPML file."""
        with self._lock:
            entries = [(value.get('name') or key, value['url']) for key, value in self._podcasts.items()]
        return Opml(content=render_opml(sorted(entries, key=lambda entry: entry[0].casefold())))

    @action()
    def hide_from_continue(self, podcast: str) -> None:
        """Take a podcast off the "continue" list until a new episode comes or one is heard."""
        self._get(podcast)
        with self._lock:
            feed = dict(self._feeds.get(podcast) or {})
        unheard = [episode for episode in self._episodes(podcast, feed) if not episode.heard]
        self._dismissed.hide(podcast, self._continue_marker(unheard))
        self._publish()

    @action()
    def play(self, podcast: str, episode: Optional[str] = None, after_episode: Optional[AfterEpisode] = None) -> None:
        """Play an episode where it stopped; without ``episode`` the newest unheard one (or the
        newest, when all are heard). ``after_episode`` also sets what plays afterwards; with 'newer' the
        oldest unheard episode comes first, so that the podcast plays in order."""
        episodes = self._episodes(podcast, self._feed(podcast))
        if not episodes:
            raise OperationError(404, 'no_episodes', f"Podcast '{podcast}' has no episodes")
        if episode is None:
            order = episodes[::-1] if after_episode == 'newer' else episodes
            chosen = next((e for e in order if not e.heard), order[0])
        else:
            chosen = next((e for e in episodes if e.id == episode), None)
            if chosen is None:
                raise OperationError(404, 'unknown_episode', f"Podcast '{podcast}' has no episode '{episode}'")
        if after_episode is not None and after_episode != self._after_episode(self._get(podcast)):
            self.set_after_episode(podcast, after_episode)
        name = self._get(podcast).get('name') or podcast
        local = self._ctx.modules.cache.files(SOURCE, cache_item(podcast, chosen.id))
        self._resume.play(f'{podcast}/{chosen.id}', [local.files[0].path if local else chosen.url],
                          names=[chosen.url], context={
            'image': chosen.image or self._get(podcast).get('image'),
            'kind': 'podcast', 'title': f'{name}: {chosen.title}', 'action': 'podcasts.play',
            'args': {'podcast': podcast, 'episode': chosen.id}})

    @action()
    def set_after_episode(self, podcast: str, after_episode: AfterEpisode) -> None:
        """Set what plays when an episode of the podcast has ended: nothing, or the next newer or older unheard one."""
        self._get(podcast)
        with self._lock:
            self._podcasts[podcast]['after_episode'] = after_episode
        self._store()
        self._publish()

    def _play_next(self, key: str) -> None:
        """An episode ended by itself: play the next unheard one if the podcast is set to go on."""
        podcast, _, ended = key.rpartition('/')
        try:
            after = self._after_episode(self._get(podcast))
            if after == 'stop':
                return
            with self._lock:
                feed = dict(self._feeds.get(podcast) or {})
            following = self._following(podcast, feed, ended, after)
            if following is None:
                following = self._following(podcast, self._feed(podcast), ended, after)
            if following is not None and self._ctx.modules.player.playerstatus().ended:
                self.play(podcast, following)
        except OperationError as error:
            logger.warning(f"Podcast '{podcast}': could not go on to the next episode: {error.message}")
        except Exception:
            logger.exception(f"Podcast '{podcast}': could not go on to the next episode")

    def _following(self, podcast: str, feed: Dict[str, Any], episode: str, after: AfterEpisode) -> Optional[str]:
        """The nearest unheard episode before (newer) or after (older) ``episode`` in the feed."""
        episodes = self._episodes(podcast, feed)
        index = next((i for i, e in enumerate(episodes) if e.id == episode), None)
        if index is None:
            return None
        candidates = reversed(episodes[:index]) if after == 'newer' else episodes[index + 1:]
        return next((e.id for e in candidates if not e.heard), None)

    @action()
    def set_heard(self, podcast: str, episode: str, heard: bool = True) -> None:
        """Mark an episode as heard (or not); either way it starts from the beginning next time."""
        self._get(podcast)
        self._resume.set_finished(f'{podcast}/{episode}', heard)
        self._publish()
