"""The parts of the (Open)Subsonic API the plugin uses: https://opensubsonic.netlify.app"""

import hashlib
import secrets
from typing import Any, Dict, List, Optional, Tuple

import requests

from lauschkiste_plugin_music_servers.source import TIMEOUT, Item, ServerError, Track

PAGE_SIZE = 500
SEARCH_LIMIT = 50
NOT_FOUND = 70
LOGIN_ERRORS = range(40, 51)


class OpenSubsonicClient:
    def __init__(self, server_url: str, api_key: str = '', username: str = '', password: str = ''):
        self.base = server_url.rstrip('/')
        self._api_key = api_key
        self._username = username
        self._password = password
        self._session = requests.Session()

    def _login(self) -> Dict[str, str]:
        if self._api_key:
            return {'apiKey': self._api_key}
        salt = secrets.token_hex(8)
        token = hashlib.md5((self._password + salt).encode(), usedforsecurity=False).hexdigest()
        return {'u': self._username, 't': token, 's': salt}

    def _params(self, **params) -> Dict[str, Any]:
        return {**self._login(), 'v': '1.16.1', 'c': 'lauschkiste', 'f': 'json', **params}

    def _get(self, method: str, **params) -> requests.Response:
        try:
            return self._session.get(f'{self.base}/rest/{method}', params=self._params(**params), timeout=TIMEOUT)
        except requests.RequestException as error:
            raise ServerError(f"The music server is not reachable: {error.__class__.__name__}") from None

    def request(self, method: str, **params) -> Optional[Dict[str, Any]]:
        """The answer; None if what was asked for does not exist."""
        response = self._get(method, **params)
        try:
            answer = response.json()['subsonic-response']
        except (ValueError, KeyError, TypeError):
            raise ServerError(f"No answer of a Subsonic server (HTTP {response.status_code})") from None
        if answer.get('status') == 'ok':
            return answer
        error = answer.get('error') or {}
        if error.get('code') == NOT_FOUND:
            return None
        if error.get('code') in LOGIN_ERRORS:
            raise ServerError(f"The music server refused the login: {error.get('message') or error['code']}")
        raise ServerError(f"The music server answered: {error.get('message') or 'unknown error'}")

    def _list(self, method: str, outer: str, inner: str, **params) -> List[Dict[str, Any]]:
        return ((self.request(method, **params) or {}).get(outer) or {}).get(inner) or []

    def items(self) -> List[Item]:
        playlists = [Item('playlist', str(p['id']), p.get('name') or str(p['id']), None, p.get('coverArt'))
                     for p in self._list('getPlaylists', 'playlists', 'playlist')]
        albums: List[Item] = []
        while True:
            page = self._list('getAlbumList2', 'albumList2', 'album', type='alphabeticalByArtist',
                              size=PAGE_SIZE, offset=len(albums))
            albums += [Item('album', str(a['id']), a.get('name') or str(a['id']), a.get('artist'), a.get('coverArt'))
                       for a in page]
            if len(page) < PAGE_SIZE:
                return playlists + albums

    def tracks(self, kind: str, id: str) -> List[Track]:
        if kind == 'playlist':
            return [self._track(song) for song in self._list('getPlaylist', 'playlist', 'entry', id=id)]
        album = (self.request('getAlbum', id=id) or {}).get('album') or {}
        return [self._track(song, album.get('artist')) for song in album.get('song') or []]

    def track(self, id: str) -> Optional[Track]:
        song = (self.request('getSong', id=id) or {}).get('song')
        return self._track(song) if song else None

    def search(self, query: str) -> List[Track]:
        songs = self._list('search3', 'searchResult3', 'song', query=query, songCount=SEARCH_LIMIT,
                           albumCount=0, artistCount=0)
        return [self._track(song) for song in songs]

    @staticmethod
    def _track(song: Dict[str, Any], albumartist: Optional[str] = None) -> Track:
        return Track(id=str(song['id']), title=song.get('title'), artist=song.get('artist'), album=song.get('album'),
                     albumartist=albumartist or song.get('displayAlbumArtist') or song.get('artist'),
                     number=song.get('track'), duration=song.get('duration'), cover=song.get('coverArt'))

    def stream(self, id: str) -> Tuple[str, Dict[str, str]]:
        request = requests.Request('GET', f'{self.base}/rest/stream', params=self._params(id=id, format='raw'))
        return str(request.prepare().url), {}

    def cover(self, id: str) -> requests.Response:
        return self._get('getCoverArt', id=id, size=400)
