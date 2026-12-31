"""WiFi of the box from the web app: the connection, the box's own hotspot, saved and visible networks.

Everything goes through ``nmcli`` (NetworkManager, the default of Raspberry Pi OS Bookworm and later). Changes run
as the user Lauschkiste runs as; where NetworkManager refuses that, they are tried again through ``sudo -n``.
"""

import logging
import os
import re
import shutil
import socket
import subprocess
import threading
import time
from typing import Any, Callable, Dict, List, Literal, Optional, Set, Tuple

from pydantic import BaseModel

from lauschkiste.plugin_api import OperationError, Plugin, action, query

logger = logging.getLogger('lauschkiste.wifi')

#: Lauschkiste's hotspot service (``lauschctl setup autohotspot``)
HOTSPOT_SERVICE = 'lauschkiste-hotspot.service'
WIFI_TYPE = '802-11-wireless'
#: Joining a network can take a while (DHCP); a wrong password fails sooner
CONNECT_TIMEOUT = 60
QUERY_TIMEOUT = 15
SCAN_TIMEOUT = 25
#: Until NetworkManager lists what a search from the open hotspot found
LIST_DELAY = 3
UUID = re.compile(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}')
DENIED = re.compile(r'not authori[sz]ed|insufficient privileges|permission denied', re.IGNORECASE)


class Hotspot(BaseModel):
    """The box's own WiFi (an access point profile of NetworkManager)."""
    configured: bool = False
    active: bool = False
    #: Name of the NetworkManager profile
    profile: Optional[str] = None
    ssid: Optional[str] = None
    #: IP address of the box on the hotspot
    address: Optional[str] = None
    #: Whether Lauschkiste's hotspot service opens it by itself when no known WiFi is in range
    automatic: bool = False


class Attempt(BaseModel):
    """The last try to join a network from the hotspot; the connection to the box is gone while it runs."""
    ssid: str
    state: Literal['connecting', 'connected', 'failed']
    #: Why it failed, as in the errors of the API (``wifi_password``)
    code: Optional[str] = None
    message: Optional[str] = None


class WifiStatus(BaseModel):
    #: NetworkManager and a WiFi device are there
    available: bool
    device: Optional[str] = None
    #: The WiFi radio is switched on
    enabled: bool = False
    connected: bool = False
    #: The network the box is connected to (not the hotspot)
    ssid: Optional[str] = None
    signal: Optional[int] = None
    address: Optional[str] = None
    #: IP address on a connected network cable, None without one
    cable: Optional[str] = None
    #: Name of the box on the network (reachable as <hostname>.local)
    hostname: str = ''
    hotspot: Hotspot = Hotspot()
    attempt: Optional[Attempt] = None


class SavedNetwork(BaseModel):
    name: str
    ssid: str
    autoconnect: bool
    priority: int
    active: bool
    in_range: bool
    #: An access point profile (the box's own hotspot), not a network to join
    hotspot: bool


class VisibleNetwork(BaseModel):
    ssid: str
    signal: int
    #: Empty for an open network
    security: str
    known: bool
    in_use: bool


def split_terse(line: str) -> List[str]:
    """Fields of a line of ``nmcli -t``: separated by ``:``, with ``\\:`` and ``\\\\`` escaped."""
    fields, current, escaped = [], '', False
    for char in line:
        if escaped:
            current += char
            escaped = False
        elif char == '\\':
            escaped = True
        elif char == ':':
            fields.append(current)
            current = ''
        else:
            current += char
    fields.append(current)
    return fields


def terse(output: str) -> List[List[str]]:
    return [split_terse(line) for line in output.splitlines() if line.strip()]


class Wifi(Plugin):
    """WiFi: connection, hotspot, saved and visible networks."""

    name = 'wifi'
    title = 'WiFi'
    interface_version = '1.0'
    concurrency = 'threadsafe'

    def __init__(self):
        self._lock = threading.Lock()
        self._run: Callable[..., subprocess.CompletedProcess] = subprocess.run
        self._sudo = False
        self._attempt: Optional[Attempt] = None
        self._thread: Optional[threading.Thread] = None

    # -- nmcli ---------------------------------------------------------------------------------

    @staticmethod
    def installed() -> bool:
        return shutil.which('nmcli') is not None

    def _nmcli(self, *args: str, timeout: float = QUERY_TIMEOUT, secret: Optional[str] = None) -> str:
        """Output of ``nmcli``; an OperationError with its message if it fails. ``secret`` is hidden in messages."""
        attempts = [['sudo', '-n']] if self._sudo else [[], ['sudo', '-n']]
        for number, prefix in enumerate(attempts):
            try:
                result = self._run([*prefix, 'nmcli', *args], capture_output=True, text=True, timeout=timeout,
                                   env={**os.environ, 'LC_ALL': 'C.UTF-8'})  # its texts are translated
            except FileNotFoundError:
                raise OperationError(409, 'wifi_unavailable', 'NetworkManager (nmcli) is not installed') from None
            except subprocess.TimeoutExpired:
                raise OperationError(504, 'wifi_timeout', 'NetworkManager did not answer in time') from None
            message = '\n'.join(line for line in (result.stderr or result.stdout or '').splitlines()
                                if not line.startswith(('Hint:', 'Warning:'))).strip()
            if result.returncode == 0:
                self._sudo = bool(prefix)
                return result.stdout
            if number == 0 and len(attempts) == 2 and DENIED.search(message):
                continue  # not allowed as this user: try again as root
            if 'Secrets were required' in message:
                raise OperationError(400, 'wifi_password', 'The WiFi password is missing or wrong')
            if secret:
                message = message.replace(secret, '***')
            raise OperationError(400, 'wifi_failed', message or f'nmcli {args[0]} failed')
        raise OperationError(403, 'wifi_denied', 'NetworkManager refused the change (password-less sudo is needed)')

    def _wifi_device(self) -> Tuple[Optional[str], str]:
        """(name of the first WiFi device, its state)"""
        for device, kind, state, *_ in terse(self._nmcli('-t', '-f', 'DEVICE,TYPE,STATE', 'device')):
            if kind == 'wifi':
                return device, state
        return None, 'unavailable'

    def _cable(self) -> Optional[str]:
        """The address of the box on a network cable, None without one."""
        for device, kind, state, *_ in terse(self._nmcli('-t', '-f', 'DEVICE,TYPE,STATE', 'device')):
            if kind == 'ethernet' and state == 'connected':
                return self._address(device)
        return None

    def _address(self, device: str) -> Optional[str]:
        for key, value, *_ in terse(self._nmcli('-t', '-f', 'IP4.ADDRESS', 'device', 'show', device)):
            if key.startswith('IP4.ADDRESS') and value:
                return value.split('/')[0]
        return None

    def _profiles(self) -> List[Dict[str, Any]]:
        """The saved WiFi profiles with their SSID, mode and state."""
        rows = terse(self._nmcli('-t', '-f', 'NAME,UUID,TYPE,AUTOCONNECT,AUTOCONNECT-PRIORITY,ACTIVE',
                                  'connection', 'show'))
        profiles = []
        for name, uuid, kind, autoconnect, priority, active in (row[:6] for row in rows if len(row) >= 6):
            if kind != WIFI_TYPE:
                continue
            try:
                output = self._nmcli('-t', '-f', '802-11-wireless.ssid,802-11-wireless.mode,ipv4.addresses',
                                     'connection', 'show', 'uuid', uuid)
            except OperationError:
                continue  # deleted in the meantime
            details = dict(row[:2] for row in terse(output) if len(row) >= 2)
            profiles.append({
                'name': name, 'uuid': uuid, 'ssid': details.get('802-11-wireless.ssid', ''),
                'hotspot': details.get('802-11-wireless.mode') == 'ap',
                'address': (details.get('ipv4.addresses') or '').split('/')[0] or None,
                'autoconnect': autoconnect == 'yes', 'priority': int(priority or 0), 'active': active == 'yes'})
        return profiles

    def _scan(self, rescan: bool) -> List[Dict[str, Any]]:
        output = self._nmcli('-t', '-f', 'IN-USE,SSID,SIGNAL,SECURITY', 'device', 'wifi', 'list', '--rescan',
                             'yes' if rescan else 'no', timeout=SCAN_TIMEOUT)
        best: Dict[str, Dict[str, Any]] = {}
        for row in terse(output):
            if len(row) < 4 or not row[1]:
                continue
            entry = {'ssid': row[1], 'signal': int(row[2] or 0), 'security': row[3].strip('-'), 'in_use': row[0] == '*'}
            known = best.get(row[1])
            if known is None or entry['in_use'] or (not known['in_use'] and entry['signal'] > known['signal']):
                best[row[1]] = entry
        return list(best.values())

    def _scan_from_hotspot(self, own: Set[str], rescan: bool) -> List[Dict[str, Any]]:
        """NetworkManager does not search while the radio is an access point, but many adapters can."""
        searched = False
        if rescan:
            device, _state = self._wifi_device()
            try:
                result = self._run(['sudo', '-n', 'iw', 'dev', str(device), 'scan', 'ap-force'], capture_output=True,
                                   text=True, errors='replace', timeout=SCAN_TIMEOUT)
                searched = result.returncode == 0
            except (OSError, subprocess.SubprocessError) as error:
                logger.debug(f'No search from the hotspot: {error}')
        deadline = time.monotonic() + (LIST_DELAY if searched else 0)
        while True:
            found = [n for n in self._scan(False) if n['ssid'] not in own]
            if found or time.monotonic() >= deadline:
                return found
            time.sleep(0.3)

    def _hotspot_service(self) -> bool:
        try:
            result = self._run(['systemctl', 'is-enabled', HOTSPOT_SERVICE], capture_output=True, text=True, timeout=5)
            return result.returncode == 0 and result.stdout.strip() == 'enabled'
        except (OSError, subprocess.SubprocessError):
            return False

    # -- operations ----------------------------------------------------------------------------

    @query(path='/status')
    def get_status(self) -> WifiStatus:
        """The WiFi connection of the box and its own hotspot."""
        if not self.installed():
            return WifiStatus(available=False, hostname=socket.gethostname())
        device, state = self._wifi_device()
        if device is None:
            return WifiStatus(available=False, hostname=socket.gethostname())
        profiles = self._profiles()
        hotspots = [p for p in profiles if p['hotspot']]
        active_hotspot = next((p for p in hotspots if p['active']), None)
        hotspot = Hotspot()
        if hotspots:
            shown = active_hotspot or hotspots[0]
            hotspot = Hotspot(configured=True, active=active_hotspot is not None, profile=shown['name'],
                              ssid=shown['ssid'], automatic=self._hotspot_service(),
                              address=(self._address(device) if active_hotspot else shown['address']))
        connected = state.startswith('connected') and active_hotspot is None
        ssid = signal = address = None
        if connected:
            current = next((n for n in self._scan(False) if n['in_use']), None)
            ssid = current['ssid'] if current else next((p['ssid'] for p in profiles if p['active']), None)
            signal = current['signal'] if current else None
            address = self._address(device)
        enabled = self._nmcli('radio', 'wifi').strip() == 'enabled'
        return WifiStatus(available=True, device=device, enabled=enabled, connected=connected, ssid=ssid, signal=signal,
                          address=address, cable=self._cable(), hostname=socket.gethostname(), hotspot=hotspot,
                          attempt=self._attempt)

    @query(path='/networks')
    def get_networks(self) -> List[SavedNetwork]:
        """The saved networks, with whether they are in range now."""
        if not self.installed():
            return []
        visible = {n['ssid'] for n in self._scan(False)}
        return [SavedNetwork(name=p['name'], ssid=p['ssid'], autoconnect=p['autoconnect'], priority=p['priority'],
                             active=p['active'], in_range=p['ssid'] in visible or p['active'], hotspot=p['hotspot'])
                for p in self._profiles()]

    @query(path='/scan')
    def scan(self, rescan: bool = True) -> List[VisibleNetwork]:
        """The WiFi networks in range, strongest first."""
        if not self.installed():
            return []
        profiles = self._profiles()
        known = {p['ssid'] for p in profiles if not p['hotspot']}
        own = {p['ssid'] for p in profiles if p['hotspot'] and p['active']}
        found = self._scan_from_hotspot(own, rescan) if own else self._scan(rescan)
        found.sort(key=lambda n: (not n['in_use'], -n['signal']))
        return [VisibleNetwork(ssid=n['ssid'], signal=n['signal'], security=n['security'], known=n['ssid'] in known,
                               in_use=n['in_use']) for n in found]

    @staticmethod
    def _validate_network(ssid: str, password: Optional[str]) -> str:
        ssid = ssid.strip()
        if not ssid or len(ssid.encode()) > 32:
            raise OperationError(422, 'invalid_ssid', 'The network name must be 1 to 32 bytes long')
        if password is not None and password != '' and not 8 <= len(password) <= 63:
            raise OperationError(422, 'invalid_password', 'A WiFi password has 8 to 63 characters')
        return ssid

    @action(path='/connect')
    def connect(self, ssid: str, password: Optional[str] = None, hidden: bool = False) -> WifiStatus:
        """Connect to a network; a new one is saved, a saved one is joined again (without a password)."""
        ssid = self._validate_network(ssid, password)
        if not self.installed():
            raise OperationError(409, 'wifi_unavailable', 'NetworkManager (nmcli) is not installed')
        with self._lock:
            if self._thread is not None and self._thread.is_alive():
                raise OperationError(409, 'wifi_busy', 'The box is switching networks already')
            profiles = self._profiles()
            hotspot = next((p for p in profiles if p['hotspot'] and p['active']), None)
            if hotspot is None:
                self._attempt = None
                try:
                    self._join(ssid, password, hidden, profiles)
                except OperationError:
                    self._recover({p['uuid'] for p in profiles}, next((p for p in profiles if p['active']), None))
                    raise
            else:
                # One radio: the hotspot has to close first, and whoever is on it loses the connection. The switch runs
                # on its own; the result is kept for when the hotspot is back or the box is reached on the new network.
                self._attempt = Attempt(ssid=ssid, state='connecting')
                self._thread = threading.Thread(target=self._switch, args=(ssid, password, hidden, hotspot),
                                                name='wifi.switch', daemon=True)
                self._thread.start()
        return self.get_status()

    @action(path='/save')
    def save_network(self, ssid: str, password: Optional[str] = None, hidden: bool = False) -> List[SavedNetwork]:
        """Save a WiFi network for automatic connection when it is in range, without joining it now."""
        ssid = self._validate_network(ssid, password)
        if not self.installed():
            raise OperationError(409, 'wifi_unavailable', 'NetworkManager (nmcli) is not installed')
        with self._lock:
            if self._thread is not None and self._thread.is_alive():
                raise OperationError(409, 'wifi_busy', 'The box is switching networks already')
            profiles = self._profiles()
            if any(p['ssid'] == ssid and not p['hotspot'] for p in profiles):
                raise OperationError(409, 'wifi_network_exists', f"WiFi '{ssid}' is already saved")
            self._add(ssid, password, hidden)
            logger.info(f"Saved WiFi '{ssid}' for later")
        return self.get_networks()

    def _add(self, ssid: str, password: Optional[str], hidden: bool) -> str:
        """Save a network, return the UUID of its profile."""
        device, _state = self._wifi_device()
        if device is None:
            raise OperationError(409, 'wifi_unavailable', 'No WiFi device is available')
        args = ['connection', 'add', 'type', 'wifi', 'ifname', device, 'con-name', ssid, 'ssid', ssid,
                'connection.autoconnect', 'yes']
        if password:
            # On the command line for the moment nmcli needs it; the box has no other users
            args += ['wifi-sec.key-mgmt', 'wpa-psk', 'wifi-sec.psk', password]
        if hidden:
            args += ['802-11-wireless.hidden', 'yes']
        added = UUID.search(self._nmcli(*args, secret=password))
        if added is None:
            raise OperationError(500, 'wifi_failed', 'NetworkManager did not name the network it saved')
        return added.group()

    def _join(self, ssid: str, password: Optional[str], hidden: bool, profiles: List[Dict[str, Any]]) -> None:
        saved = [p for p in profiles if p['ssid'] == ssid and not p['hotspot']]
        if saved and not password:
            self._nmcli('connection', 'up', 'uuid', saved[0]['uuid'], timeout=CONNECT_TIMEOUT)
        else:
            # Not "device wifi connect": it fails on a network that is saved already or not in the last scan
            uuid = self._add(ssid, password, hidden)
            self._nmcli('connection', 'up', 'uuid', uuid, timeout=CONNECT_TIMEOUT, secret=password)
            for old in saved:
                self._nmcli('connection', 'delete', 'uuid', old['uuid'])
        logger.info(f"Connected to WiFi '{ssid}'")

    def _switch(self, ssid: str, password: Optional[str], hidden: bool, hotspot: Dict[str, Any]) -> None:
        """Close the hotspot, join the network; open the hotspot again if that fails."""
        before = {p['uuid'] for p in self._profiles()}
        try:
            self._nmcli('connection', 'down', 'uuid', hotspot['uuid'])
            self._join(ssid, password, hidden, self._profiles())
            self._attempt = Attempt(ssid=ssid, state='connected')
        except OperationError as error:
            logger.warning(f"Could not join WiFi '{ssid}' from the hotspot: {error.message}")
            self._recover(before, hotspot)
            self._attempt = Attempt(ssid=ssid, state='failed', code=error.code, message=error.message)
        except Exception as error:  # the thread must not end with the hotspot closed
            logger.exception(f"Switching to WiFi '{ssid}' failed")
            self._recover(before, hotspot)
            self._attempt = Attempt(ssid=ssid, state='failed', message=str(error))

    def _recover(self, before: set, previous: Optional[Dict[str, Any]]) -> None:
        """Forget the profile the failed try left behind and go back to the network or hotspot used before."""
        try:
            for profile in self._profiles():
                if profile['uuid'] not in before and not profile['hotspot']:
                    self._nmcli('connection', 'delete', 'uuid', profile['uuid'])
        except Exception as error:
            logger.error(f"Could not remove the network that failed: {error}")
        if previous is None:
            return
        try:
            if not any(p['uuid'] == previous['uuid'] and p['active'] for p in self._profiles()):
                self._nmcli('connection', 'up', 'uuid', previous['uuid'], timeout=CONNECT_TIMEOUT)
        except Exception as error:
            logger.error(f"Could not go back to '{previous['name']}': {error}")

    @action(path='/forget')
    def forget(self, name: str) -> List[SavedNetwork]:
        """Delete a saved network (not the hotspot)."""
        with self._lock:
            profile = next((p for p in self._profiles() if p['name'] == name), None)
            if profile is None:
                raise OperationError(404, 'unknown_network', f"No saved network '{name}'")
            if profile['hotspot']:
                raise OperationError(409, 'hotspot', 'The hotspot is not a network to forget; see "Away from home"')
            self._nmcli('connection', 'delete', 'uuid', profile['uuid'])
            logger.info(f"Forgot WiFi '{name}'")
        return self.get_networks()
