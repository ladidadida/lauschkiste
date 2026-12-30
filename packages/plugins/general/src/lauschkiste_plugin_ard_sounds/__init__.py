"""Shows of ARD Sounds (formerly ARD Audiothek) as podcasts.

Many shows there have no RSS feed. With this plugin the address of a show page
(``https://www.ardsounds.de/sendung/<name>/urn:ard:show:<id>/``, the ARD Audiothek's addresses work too) can be
subscribed like a feed, and ARD Sounds is one more place to search for podcasts. Episodes the publisher only allows
to stream cannot be downloaded.
"""

from pydantic import BaseModel, Field

from lauschkiste.plugin_api import Plugin
from lauschkiste_plugin_ard_sounds.client import ArdSounds as ArdSoundsClient

KEY = 'ard_sounds'


class ArdSoundsSettings(BaseModel):
    search: bool = Field(True, title='Search in ARD Sounds', description='What you type is sent to the ARD')


class ArdSounds(Plugin):
    """Subscribe to shows of ARD Sounds and search for them."""

    name = 'ard_sounds'
    title = 'ARD Sounds'
    interface_version = '1.0'
    requires = {'podcasts': '>=4.1,<5'}
    settings = ArdSoundsSettings

    def start(self, ctx) -> None:
        self._ctx = ctx
        self._client = ArdSoundsClient()
        ctx.modules.podcasts.feeds.register(KEY, self._client)
        self._register_search()

    def settings_changed(self, changed) -> bool:
        self._register_search()
        return True

    def _register_search(self) -> None:
        directories = self._ctx.modules.podcasts.directories
        directories.unregister(KEY)
        if self._ctx.config.get('search', default=True):
            directories.register(KEY, self._client)
