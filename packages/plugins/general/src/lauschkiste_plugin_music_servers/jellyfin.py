"""The parts of the Jellyfin API the plugin uses: https://api.jellyfin.org"""

import threading
import uuid
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote

import requests

from lauschkiste_plugin_music_servers.source import TIMEOUT, Item, ServerError, Track

PAGE_SIZE = 500
SEARCH_LIMIT = 50
TICKS_PER_SEC = 10_000_000


class JellyfinClient:
    def __init__(self, server_url: str, username: str, password: str):
        self.base = server_url.rstrip('/')
        self._username = username
        self._password = password
        self._device = uuid.uuid5(uuid.NAMESPACE_URL, f'lauschkiste:{uuid.getnode()}').hex
        self._session = requests.Session()
        self._login_lock = threading.Lock()
        self._token: Optional[str] = None
        self._user = ''

    # -- login ----------------------------------------------------------------------------------

    def _headers(self, token: Optional[str]) -> Dict[str, str]:
        fields = f'Client="Lauschkiste", Device="Lauschkiste", DeviceId="{self._device}", Version="1"'
        return {'Authorization': f'MediaBrowser {fields}' + (f', Token="{token}"' if token else '')}

    def _send(self, method: str, path: str, token: Optional[str], **kwargs) -> requests.Response:
        try:
            return self._session.request(method, self.base + path, headers=self._headers(token), timeout=TIMEOUT,
                                         **kwargs)
        except requests.RequestException as error:
            raise ServerError(f"Jellyfin is not reachable: {error.__class__.__name__}") from None

    def _login(self, refused: Optional[str] = None) -> str:
        """The access token; a new one if there is none yet or the server ``refused`` the current one."""
        with self._login_lock:
            if self._token and self._token != refused:
                return self._token
            self._token = None
            response = self._send('POST', '/Users/AuthenticateByName', None,
                                  json={'Username': self._username, 'Pw': self._password})
            if response.status_code in (400, 401, 403):
                raise ServerError("Jellyfin refused the user name or password")
            answer = self._json(response, 'the login')
            try:
                token, self._user = str(answer['AccessToken']), str(answer['User']['Id'])
            except (KeyError, TypeError):
                raise ServerError("Jellyfin's answer to the login is not understood") from None
            self._token = token
            return token

    def _request(self, path: str, **params) -> requests.Response:
        token = self._login()
        response = self._send('GET', path, token, params=params)
        if response.status_code == 401:
            response = self._send('GET', path, self._login(refused=token), params=params)
        return response

    @staticmethod
    def _json(response: requests.Response, what: str) -> Any:
        if not response.ok:
            raise ServerError(f"Jellyfin answered {response.status_code} for {what}")
        try:
            return response.json()
        except ValueError:
            raise ServerError(f"No answer of a Jellyfin server for {what}") from None

    def _items(self, path: str = '/Items', **params) -> List[Dict[str, Any]]:
        self._login()
        response = self._request(path, userId=self._user, **params)
        if response.status_code in (400, 404):
            return []
        return self._json(response, path).get('Items') or []

    # -- the catalog ----------------------------------------------------------------------------

    def items(self) -> List[Item]:
        playlists = [entry for entry in self._pages(includeItemTypes='Playlist', sortBy='SortName')
                     if entry.get('MediaType') in (None, 'Audio', 'Unknown')]
        albums = self._pages(includeItemTypes='MusicAlbum', sortBy='AlbumArtist,SortName')
        return [self._item('playlist', entry) for entry in playlists] + [self._item('album', entry) for entry in albums]

    def _pages(self, **params) -> List[Dict[str, Any]]:
        entries: List[Dict[str, Any]] = []
        while True:
            page = self._items(recursive='true', startIndex=len(entries), limit=PAGE_SIZE, **params)
            entries += page
            if len(page) < PAGE_SIZE:
                return entries

    @staticmethod
    def _item(kind: str, entry: Dict[str, Any]) -> Item:
        return Item(kind, entry['Id'], entry.get('Name') or entry['Id'], entry.get('AlbumArtist') or None,
                    entry['Id'] if (entry.get('ImageTags') or {}).get('Primary') else None)

    def tracks(self, kind: str, id: str) -> List[Track]:
        if kind == 'playlist':
            entries = self._items(f"/Playlists/{quote(id, safe='')}/Items")
        else:
            entries = self._items(parentId=id, recursive='true', includeItemTypes='Audio',
                                  sortBy='ParentIndexNumber,IndexNumber,SortName')
        return [self._track(entry) for entry in entries if entry.get('Type', 'Audio') == 'Audio']

    def track(self, id: str) -> Optional[Track]:
        # Jellyfin ignores a malformed id and lists something else
        entry = next((entry for entry in self._items(ids=id) if entry['Id'] == id), None)
        return self._track(entry) if entry else None

    def search(self, query: str) -> List[Track]:
        return [self._track(entry) for entry in self._items(searchTerm=query, recursive='true',
                                                            includeItemTypes='Audio', limit=SEARCH_LIMIT)]

    @staticmethod
    def _track(entry: Dict[str, Any]) -> Track:
        if (entry.get('ImageTags') or {}).get('Primary'):
            cover = entry['Id']
        else:
            cover = entry.get('AlbumId') if entry.get('AlbumPrimaryImageTag') else None
        ticks = entry.get('RunTimeTicks')
        return Track(id=entry['Id'], title=entry.get('Name'), artist=', '.join(entry.get('Artists') or []) or None,
                     album=entry.get('Album'), albumartist=entry.get('AlbumArtist') or None,
                     number=entry.get('IndexNumber'), duration=ticks / TICKS_PER_SEC if ticks else None, cover=cover)

    # -- files ----------------------------------------------------------------------------------

    def stream(self, id: str) -> Tuple[str, Dict[str, str]]:
        return f"{self.base}/Audio/{quote(id, safe='')}/stream?static=true", self._headers(self._login())

    def cover(self, id: str) -> requests.Response:
        return self._request(f"/Items/{quote(id, safe='')}/Images/Primary", maxWidth=400)
