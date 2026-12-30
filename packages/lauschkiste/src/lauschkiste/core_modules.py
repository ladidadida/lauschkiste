"""The core modules the daemon always starts. Order is irrelevant, ``requires`` decides."""

from lauschkiste.modules.audiobooks.module import Audiobooks
from lauschkiste.modules.cache.module import Cache
from lauschkiste.modules.display.module import Display
from lauschkiste.modules.hardware.module import Hardware
from lauschkiste.modules.input.module import InputDevices
from lauschkiste.modules.kiosk.module import Kiosk
from lauschkiste.modules.kiosk.standard import KioskStandard
from lauschkiste.modules.jingle.module import Jingle
from lauschkiste.modules.library.module import Library
from lauschkiste.modules.player.module import Player
from lauschkiste.modules.playlists.module import Playlists
from lauschkiste.modules.podcasts.module import Podcasts
from lauschkiste.modules.radio.module import Radio
from lauschkiste.modules.cards.module import Cards
from lauschkiste.modules.rfid.module import Rfid
from lauschkiste.modules.system.module import System
from lauschkiste.modules.time_limits.module import TimeLimits
from lauschkiste.modules.timers.module import Timers
from lauschkiste.modules.volume.module import Volume

CORE_MODULES = [
    System,
    Hardware,
    Display,
    Kiosk,
    KioskStandard,
    Library,
    Player,
    Audiobooks,
    Playlists,
    Cache,
    Radio,
    Podcasts,
    Volume,
    Timers,
    TimeLimits,
    Jingle,
    InputDevices,
    Cards,
    Rfid,
]
