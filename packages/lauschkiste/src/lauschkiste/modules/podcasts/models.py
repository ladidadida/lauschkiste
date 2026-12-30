"""The data of the podcasts module: settings, podcasts, episodes, search results and events."""

from typing import Any, Dict, List, Literal, Optional, Protocol

from pydantic import BaseModel, Field

#: What plays when an episode has ended: nothing, or the next unheard episode in this direction
AfterEpisode = Literal['stop', 'newer', 'older']


class PodcastSettings(BaseModel):
    refresh_minutes: int = Field(60, ge=5, le=1440, json_schema_extra={'step': 5},
                                title='Fetch episodes again after (minutes)')
    max_episodes: int = Field(100, ge=10, le=1000, json_schema_extra={'step': 10}, title='Episodes kept per podcast')
    rewind_sec: float = Field(10, ge=0, le=120, title='Go back when continuing (seconds)')


class Podcast(BaseModel):
    id: str
    name: str
    url: str
    image: Optional[str] = None
    episodes: int = 0
    unheard: int = 0
    updated_at: Optional[str] = None
    #: taken off the "continue" list; it comes back with a new episode or when one is heard
    hidden: bool = False
    after_episode: AfterEpisode = 'stop'


class Episode(BaseModel):
    id: str
    #: the item id at ``cache`` (the episode can be downloaded)
    item: str = ''
    #: 'stream' (played over the network) or 'cached' (downloaded to the box)
    availability: str = 'stream'
    title: str
    url: str
    published: Optional[str] = None
    duration: Optional[float] = None
    image: Optional[str] = None
    #: False when the publisher allows streaming only
    downloadable: bool = True
    elapsed: float = 0.0
    heard: bool = False


class PodcastHit(BaseModel):
    """A podcast found in a directory."""
    title: str
    feed_url: str
    author: Optional[str] = None
    image: Optional[str] = None
    directory: str = ''
    subscribed: bool = False


class SearchResult(BaseModel):
    hits: List[PodcastHit]
    #: directory id -> why it gave no answer
    errors: Dict[str, str] = {}


class DirectoryInfo(BaseModel):
    id: str
    label: str


class ImportResult(BaseModel):
    added: List[str]
    already_subscribed: int = 0
    invalid: int = 0


class Opml(BaseModel):
    content: str


class PodcastDirectory(Protocol):
    """A place to find podcasts, registered at ``podcasts.directories`` by a plugin."""

    def search(self, term: str, limit: int) -> List[Dict[str, Any]]:
        """Podcasts matching ``term`` as mappings with ``title``, ``feed_url`` and optionally ``author``, ``image``."""

    def top(self, limit: int) -> List[Dict[str, Any]]:
        """Popular podcasts, same mappings."""


class PodcastFeedSource(Protocol):
    """Episodes of pages that are no RSS or Atom feed, registered at ``podcasts.feeds`` by a plugin."""

    def handles(self, url: str) -> bool:
        """Whether ``url`` is one of this source's pages."""

    def fetch(self, url: str) -> Dict[str, Any]:
        """``{'title', 'image', 'episodes': [{'guid', 'title', 'url', 'published', 'duration', 'image',
        'downloadable'}]}``; ``published`` is an ISO 8601 time, ``downloadable`` may be left out (True).
        Raises ``FeedError`` when the page cannot be read."""


class PodcastsChanged(BaseModel):
    podcasts: List[Podcast]
