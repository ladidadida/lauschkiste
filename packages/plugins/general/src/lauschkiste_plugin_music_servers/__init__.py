"""Music from a server at home: albums and playlists next to those of the library.

Enable with::

    plugins:
      opensubsonic:
        server_url: http://nas:4533
        username: box
      jellyfin:
        server_url: http://nas:8096
        username: box

Passwords and the API key are secrets: they are entered in the web app and kept in ``secrets.yaml``.
"""

from typing import Any, Optional

from pydantic import BaseModel, Field

from lauschkiste.plugin_api import Plugin, query
from lauschkiste_plugin_music_servers.jellyfin import JellyfinClient
from lauschkiste_plugin_music_servers.opensubsonic import OpenSubsonicClient
from lauschkiste_plugin_music_servers.source import MusicServerSource

REQUIRES = {'library': '>=1.3,<2', 'player': '>=8.0,<9'}


class ServerStatus(BaseModel):
    configured: bool
    reachable: bool
    error: Optional[str] = None


class OpenSubsonicSettings(BaseModel):
    server_url: str = Field('', title='Server address', description='e.g. https://music.example.org or http://nas:4533')
    api_key: str = Field('', title='API key', json_schema_extra={'secret': True},
                         description='If the server has API keys; otherwise user name and password. '
                                     'Leave empty to keep the current one.')
    username: str = Field('', title='User name', description='Leave empty to use the API key')
    password: str = Field('', title='Password', json_schema_extra={'secret': True},
                          description='Leave empty to keep the current one.')
    refresh_minutes: int = Field(10, ge=1, le=1440, title='Ask for new music every (minutes)')


class JellyfinSettings(BaseModel):
    server_url: str = Field('', title='Server address',
                            description='e.g. https://jellyfin.example.org or http://nas:8096')
    username: str = Field('', title='User name',
                          description='Best a user of its own that only sees the music for the box')
    password: str = Field('', title='Password', json_schema_extra={'secret': True},
                          description='Leave empty to keep the current one.')
    refresh_minutes: int = Field(10, ge=1, le=1440, title='Ask for new music every (minutes)')


def add_cover_route(router, source: MusicServerSource) -> None:
    from fastapi.concurrency import run_in_threadpool
    from fastapi.responses import JSONResponse, Response

    @router.get(source.cover_route + '/{cover:path}', tags=[source.name])
    async def cover_file(cover: str):
        picture = await run_in_threadpool(source.load_cover, cover)
        if picture is None:
            return JSONResponse(status_code=404, content={'error': {'code': 'unknown_cover', 'message': cover}})
        return Response(picture[0], media_type=picture[1], headers={'Cache-Control': 'public, max-age=86400'})


class OpenSubsonic(Plugin):
    """Music from a server with the Subsonic interface (Navidrome, Gonic, Ampache, ...)."""

    name = 'opensubsonic'
    title = 'OpenSubsonic'
    interface_version = '1.0'
    requires = REQUIRES
    settings = OpenSubsonicSettings

    def __init__(self):
        self._source = MusicServerSource(self.name, self.title)

    def start(self, ctx) -> None:
        self._ctx = ctx
        self._configure()
        ctx.modules.library.sources.register(self.name, self._source)
        ctx.modules.player.resolvers.register(self.name, self._source)

    def settings_changed(self, changed) -> bool:
        self._configure()
        return True

    def _configure(self) -> None:
        def setting(name: str) -> Any:
            return self._ctx.config.get(name, default='')

        client = None
        if setting('server_url') and (setting('api_key') or setting('username')):
            api_key = '' if setting('username') else setting('api_key')
            client = OpenSubsonicClient(setting('server_url'), api_key, setting('username'), setting('password'))
        self._source.configure(client, self._ctx.config.get('refresh_minutes', default=10))

    @query(path='/status')
    def status(self) -> ServerStatus:
        """Whether the server is set up and answered the last request."""
        return ServerStatus(**self._source.status())

    def extra_routes(self, router) -> None:
        add_cover_route(router, self._source)


class Jellyfin(Plugin):
    """Music from a Jellyfin server."""

    name = 'jellyfin'
    title = 'Jellyfin'
    interface_version = '1.0'
    requires = REQUIRES
    settings = JellyfinSettings

    def __init__(self):
        self._source = MusicServerSource(self.name, self.title)

    def start(self, ctx) -> None:
        self._ctx = ctx
        self._configure()
        ctx.modules.library.sources.register(self.name, self._source)
        ctx.modules.player.resolvers.register(self.name, self._source)

    def settings_changed(self, changed) -> bool:
        self._configure()
        return True

    def _configure(self) -> None:
        def setting(name: str) -> Any:
            return self._ctx.config.get(name, default='')

        client = None
        if setting('server_url') and setting('username'):
            client = JellyfinClient(setting('server_url'), setting('username'), setting('password'))
        self._source.configure(client, self._ctx.config.get('refresh_minutes', default=10))

    @query(path='/status')
    def status(self) -> ServerStatus:
        """Whether the server is set up and answered the last request."""
        return ServerStatus(**self._source.status())

    def extra_routes(self, router) -> None:
        add_cover_route(router, self._source)
