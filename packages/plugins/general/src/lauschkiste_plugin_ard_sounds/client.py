"""ARD Sounds (formerly ARD Audiothek): shows read through the GraphQL API behind the web site."""

import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

import requests

from lauschkiste.content.podcasts.feed import FeedError

API_URL = 'https://api.ardaudiothek.de/graphql'
HOSTS = ('ardsounds.de', 'ardaudiothek.de')
TIMEOUT = (5, 15)
USER_AGENT = 'Lauschkiste (podcasts)'
IMAGE_WIDTH = 600
MAX_EPISODES = 500

SHOW = re.compile(r'/sendung/(?:[^/]+/)?(urn:ard:show:[0-9a-f]+|\d+)/?$')

SHOW_QUERY = '''query($id: ID!, $first: Int) {
  show(id: $id) {
    title
    image { url1X1 }
    items(first: $first) {
      nodes {
        id title publishDate duration isPublished
        image { url1X1 }
        audios { url downloadUrl allowDownload mimeType }
      }
    }
  }
}'''

SEARCH_QUERY = '''query($term: String!, $limit: Int) {
  search(query: $term, limit: $limit) {
    programSets { nodes { title sharingUrl image { url1X1 } publicationService { title } } }
  }
}'''


def show_id(url: str) -> Optional[str]:
    """The show's id in a page address of ARD Sounds or the ARD Audiothek, None for other pages."""
    match = SHOW.search(urlparse(url).path)
    return match.group(1) if match else None


def _image(image: Optional[Dict[str, Any]]) -> Optional[str]:
    url = (image or {}).get('url1X1')
    return url.replace('{width}', str(IMAGE_WIDTH)) if url else None


def _published(value: Optional[str]) -> Optional[str]:
    try:
        return datetime.fromisoformat(value).astimezone(timezone.utc).isoformat() if value else None
    except ValueError:
        return None


def _audio(audios: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """The file to play: an MP3 if there is one; a download address when downloading is allowed."""
    audios = [audio for audio in audios or [] if audio.get('url') or audio.get('downloadUrl')]
    if not audios:
        return None
    chosen = next((audio for audio in audios if 'mp3' in (audio.get('mimeType') or '')), audios[0])
    downloadable = bool(chosen.get('allowDownload') and chosen.get('downloadUrl'))
    return {'url': chosen['downloadUrl'] if downloadable else chosen.get('url') or chosen['downloadUrl'],
            'downloadable': downloadable}


class ArdSounds:
    """A ``podcasts.feeds`` source for show pages, and a ``podcasts.directories`` search."""

    def __init__(self, label: str = 'ARD Sounds', url: str = API_URL):
        self.label = label
        self.url = url

    def _query(self, query: str, variables: Dict[str, Any]) -> Dict[str, Any]:
        try:
            response = requests.post(self.url, json={'query': query, 'variables': variables},
                                     headers={'User-Agent': USER_AGENT}, timeout=TIMEOUT)
            response.raise_for_status()
            answer = response.json()
        except requests.RequestException as error:
            raise FeedError(f'ARD Sounds is not reachable ({error.__class__.__name__})') from None
        except ValueError:
            raise FeedError('ARD Sounds did not answer with JSON') from None
        if answer.get('errors'):
            raise FeedError(f"ARD Sounds: {answer['errors'][0].get('message')}")
        return answer.get('data') or {}

    def handles(self, url: str) -> bool:
        host = (urlparse(url).hostname or '').lower()
        return any(host == name or host.endswith(f'.{name}') for name in HOSTS)

    def fetch(self, url: str) -> Dict[str, Any]:
        identifier = show_id(url)
        if identifier is None:
            raise FeedError('Only shows of ARD Sounds can be subscribed (an address with /sendung/)')
        show = self._query(SHOW_QUERY, {'id': identifier, 'first': MAX_EPISODES}).get('show')
        if not show:
            raise FeedError(f'ARD Sounds has no show {identifier}')
        episodes = []
        for node in (show.get('items') or {}).get('nodes') or []:
            audio = _audio(node.get('audios'))
            if audio is None or node.get('isPublished') is False:
                continue
            episodes.append({
                'guid': f"ard:{node['id']}",
                'title': node.get('title') or node['id'],
                'url': audio['url'],
                'published': _published(node.get('publishDate')),
                'duration': float(node['duration']) if node.get('duration') else None,
                'image': _image(node.get('image')),
                'downloadable': audio['downloadable'],
            })
        return {'title': show.get('title'), 'image': _image(show.get('image')), 'episodes': episodes}

    def search(self, term: str, limit: int) -> List[Dict[str, Any]]:
        data = self._query(SEARCH_QUERY, {'term': term, 'limit': limit})
        nodes = ((data.get('search') or {}).get('programSets') or {}).get('nodes') or []
        return [{'title': node.get('title'), 'feed_url': node.get('sharingUrl'),
                 'author': (node.get('publicationService') or {}).get('title'), 'image': _image(node.get('image'))}
                for node in nodes]

    def top(self, limit: int) -> List[Dict[str, Any]]:
        return []
