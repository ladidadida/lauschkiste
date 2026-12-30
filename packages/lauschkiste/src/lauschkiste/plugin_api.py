"""Everything a plugin may import from Lauschkiste; the rest is internal and can move without notice.

::

    from lauschkiste.plugin_api import Plugin, action, query

Changes here are versioned with the framework contract (``CONTRACT_VERSION``). Core modules do not import this
module. Setup steps of a plugin additionally use ``lauschkiste_cli.setup``.
"""

# The framework: what a plugin is made of
from lauschkiste.framework import (
    CONTRACT_VERSION, ActionEntry, Context, ExtensionPoint, OperationError, Plugin, action, event, extension_point, query,
)
from lauschkiste.framework.plugins import install_command

# Settings, files and paths
from lauschkiste.common.config import get_handler as get_config
from lauschkiste.common.config import write_yaml as save_config
from lauschkiste.common.paths import library_root
from lauschkiste.common.paths import resolve as resolve_path
from lauschkiste.common.statefile import read_json, read_yaml, write_json

# Output in the terminal
from lauschkiste.common.simplecolors import Colors

# What a plugin implements or uses at the extension points of the core modules
from lauschkiste.common.continue_listening import PositionStore
from lauschkiste.modules.audiobooks.source import AudiobookSource
from lauschkiste.modules.cache import CacheFile, CachePlan, CacheProvider
from lauschkiste.modules.hardware.module import Claim, ClaimProvider, Device
from lauschkiste.modules.kiosk.app import KioskApp
from lauschkiste.modules.library.source import LibrarySource
from lauschkiste.modules.player.backend import LevelMeter, PlayerBackend, Resolver
from lauschkiste.modules.podcasts.feed import FeedError
from lauschkiste.modules.podcasts.models import PodcastDirectory, PodcastFeedSource
from lauschkiste.modules.radio.models import RadioDirectory
from lauschkiste.modules.rfid import ReaderBaseClass
from lauschkiste.modules.rfid.module import ReaderDriver

__all__ = [
    'CONTRACT_VERSION', 'ActionEntry', 'AudiobookSource', 'CacheFile', 'CachePlan', 'CacheProvider', 'Claim',
    'ClaimProvider', 'Colors', 'Context', 'Device', 'ExtensionPoint', 'FeedError', 'KioskApp', 'LevelMeter',
    'LibrarySource', 'OperationError', 'PlayerBackend', 'Plugin', 'PodcastDirectory', 'PodcastFeedSource',
    'PositionStore', 'RadioDirectory', 'ReaderBaseClass', 'ReaderDriver', 'Resolver', 'action', 'event',
    'extension_point', 'get_config', 'install_command', 'library_root', 'query', 'read_json', 'read_yaml',
    'resolve_path', 'save_config', 'write_json',
]
