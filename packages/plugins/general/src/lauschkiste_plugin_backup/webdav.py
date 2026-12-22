"""A small WebDAV client: what a backup needs of a Nextcloud, ownCloud or any other WebDAV server.

It knows nothing about backups; it lists, reads, writes and deletes files in one folder.
"""

import logging
import posixpath
from dataclasses import dataclass
from email.utils import parsedate_to_datetime
from typing import List, Optional
from urllib.parse import quote, unquote, urlsplit
from xml.etree import ElementTree

import requests

logger = logging.getLogger('lauschkiste.backup.webdav')

DAV = '{DAV:}'
NEXTCLOUD_PATH = '/remote.php/dav/files/'
PROPFIND_BODY = ('<?xml version="1.0"?><d:propfind xmlns:d="DAV:"><d:prop><d:getcontentlength/>'
                 '<d:getlastmodified/><d:resourcetype/></d:prop></d:propfind>')

MESSAGES = {
    401: 'The server refused the user name or password (with two-factor login use an app password)',
    403: 'The server does not allow this',
    404: 'The folder or file was not found',
    423: 'The file is locked on the server',
    503: 'The server is not available (maintenance mode?)',
    507: 'The server is out of storage space',
}


class WebDavError(Exception):
    def __init__(self, message: str, status: Optional[int] = None):
        super().__init__(message)
        self.status = status


@dataclass
class Entry:
    name: str
    size: int
    modified: Optional[str]


def folder_url(server_url: str, username: str, folder: str = '', webdav_url: str = '') -> str:
    """The address of the backup folder.

    ``webdav_url`` (any WebDAV folder) is used as given. Otherwise ``server_url`` is a Nextcloud address
    (``https://cloud.example.org``, optionally already ending in ``/remote.php/dav/files/<user>``) and the
    folder is a path below the user's files. An address that already is a WebDAV address (e.g. an ownCloud
    Infinite Scale space, ``https://host/dav/spaces/<id>/backups``) is used as given, the folder below it."""
    parts = [segment for segment in folder.strip().split('/') if segment]
    if webdav_url.strip():
        base = webdav_url.strip().rstrip('/')
    else:
        server = server_url.strip().rstrip('/')
        if not server:
            return ''
        if NEXTCLOUD_PATH in server or _is_webdav_address(server):
            base = server
        else:
            if not username:
                return ''
            base = f'{server}{NEXTCLOUD_PATH}{quote(username, safe="")}'
    return base + ''.join('/' + quote(segment, safe='') for segment in parts) + '/'


def _is_webdav_address(url: str) -> bool:
    """Whether a server address already points into WebDAV (``/dav/...`` or ``/webdav``) and needs no path added."""
    segments = [segment for segment in urlsplit(url).path.split('/') if segment]
    return 'dav' in segments or 'webdav' in segments


class WebDavClient:
    def __init__(self, url: str, username: str = '', password: str = '', verify: bool = True, timeout: float = 30.0):
        if not url:
            raise WebDavError('No server address is set')
        self.url = url if url.endswith('/') else url + '/'
        self.timeout = timeout
        self.session = requests.Session()
        self.session.verify = verify
        if username:
            self.session.auth = (username, password)
        self.session.headers['User-Agent'] = 'Lauschkiste'

    def _request(self, method: str, url: str, ok: tuple, **kwargs) -> requests.Response:
        try:
            response = self.session.request(method, url, timeout=self.timeout, **kwargs)
        except requests.exceptions.SSLError as error:
            raise WebDavError(f"The server's certificate was not accepted: {error}") from None
        except requests.exceptions.RequestException as error:
            raise WebDavError(f'The server could not be reached: {error.__class__.__name__}') from None
        if response.status_code not in ok:
            raise WebDavError(MESSAGES.get(response.status_code, f'The server answered {response.status_code}'),
                              response.status_code)
        return response

    def _file_url(self, name: str) -> str:
        if '/' in name or name in ('', '.', '..'):
            raise WebDavError(f"'{name}' is not a file name")
        return self.url + quote(name, safe='')

    def make_folders(self) -> None:
        """Create the folder and the ones above it that are missing (MKCOL is not recursive)."""
        split = urlsplit(self.url)
        segments = [segment for segment in split.path.split('/') if segment]
        urls = [f'{split.scheme}://{split.netloc}/' + '/'.join(segments[:depth]) + '/'
                for depth in range(1, len(segments) + 1)]
        existing = 0
        for depth in range(len(urls), 0, -1):
            if self._exists(urls[depth - 1]):
                existing = depth
                break
        for url in urls[existing:]:
            self._request('MKCOL', url, (201, 405))

    def _exists(self, url: str) -> bool:
        try:
            self._request('PROPFIND', url, (207,), headers={'Depth': '0'}, data=PROPFIND_BODY)
            return True
        except WebDavError:
            return False

    def check(self) -> None:
        """Make sure the folder exists and the login works."""
        self.make_folders()
        self._request('PROPFIND', self.url, (207,), headers={'Depth': '0'}, data=PROPFIND_BODY)

    def list(self) -> List[Entry]:
        response = self._request('PROPFIND', self.url, (207,), headers={'Depth': '1'}, data=PROPFIND_BODY)
        try:
            tree = ElementTree.fromstring(response.content)
        except ElementTree.ParseError:
            raise WebDavError('The server sent a listing that can not be read') from None
        entries = []
        for item in tree.iter(DAV + 'response'):
            href = item.findtext(DAV + 'href') or ''
            if href.endswith('/') or item.find(f'.//{DAV}collection') is not None:
                continue
            name = unquote(posixpath.basename(urlsplit(href).path))
            size = item.findtext(f'.//{DAV}getcontentlength')
            modified = item.findtext(f'.//{DAV}getlastmodified')
            entries.append(Entry(name, int(size) if size and size.isdigit() else 0, _iso(modified)))
        return entries

    def get(self, name: str) -> bytes:
        return self._request('GET', self._file_url(name), (200,)).content

    def put(self, name: str, data: bytes) -> None:
        """Upload under a temporary name and move it into place, so a broken upload is never listed as a file."""
        target = self._file_url(name)
        temporary = self._file_url(name + '.part')
        self._request('PUT', temporary, (200, 201, 204), data=data)
        try:
            self._request('MOVE', temporary, (201, 204), headers={'Destination': target, 'Overwrite': 'T'})
        except WebDavError as error:
            self._request('DELETE', temporary, (200, 204, 404))
            if error.status not in (501, 405):
                raise
            logger.info("The server can't move files; uploading directly")
            self._request('PUT', target, (200, 201, 204), data=data)

    def delete(self, name: str) -> None:
        self._request('DELETE', self._file_url(name), (200, 204, 404))


def _iso(value: Optional[str]) -> Optional[str]:
    try:
        return parsedate_to_datetime(value).isoformat(timespec='seconds') if value else None
    except (TypeError, ValueError):
        return None
