"""Tells a restart from switching the box on or off, so a restart (e.g. after an update at night) makes no sound.

Only for the systemd service. A marker in the runtime directory, which is lost when the box is switched off, tells that
the service ran before; a file on the disk carries the information over a reboot of the box, for one start.
"""

import logging
import os
import subprocess
from pathlib import Path
from typing import Optional

import lauschkiste.common.paths
from lauschkiste.modules.system.module import own_unit

logger = logging.getLogger('lauschkiste.restart')

SYSTEMCTL_TIMEOUT_SEC = 3


def _marker() -> Optional[Path]:
    runtime = os.environ.get('XDG_RUNTIME_DIR')
    return Path(runtime) / 'lauschkiste-started' if runtime and own_unit() else None


def _reboot_flag() -> Path:
    return lauschkiste.common.paths.settings_dir() / 'quiet_start'


def _systemctl(*args: str) -> str:
    try:
        return subprocess.run(['systemctl', *args], capture_output=True, text=True,
                              timeout=SYSTEMCTL_TIMEOUT_SEC).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ''


def started_again() -> bool:
    """Whether this start follows a restart of the service or a reboot. Call it once per start: it uses up the flag."""
    marker = _marker()
    if marker is None:
        return False
    flag = _reboot_flag()
    again = marker.exists() or flag.exists()
    try:
        flag.unlink(missing_ok=True)
        marker.touch()
    except OSError as error:
        logger.warning(f"Could not remember the start: {error}")
    return again


def starts_again() -> bool:
    """Whether Lauschkiste is stopped for a restart. In doubt False, as when the box is switched off."""
    if _marker() is None:
        return False
    state = _systemctl('is-system-running').strip()
    if state != 'stopping':
        return state in ('running', 'degraded', 'starting', 'maintenance')
    if 'reboot.target' not in _systemctl('list-jobs', '--no-legend', '--plain'):
        return False
    try:
        _reboot_flag().touch()
    except OSError as error:
        logger.warning(f"Could not remember the reboot: {error}")
    return True
