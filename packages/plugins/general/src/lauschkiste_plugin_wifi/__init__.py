"""WiFi of the box from the web app: the connection, the box's own hotspot, saved and visible networks.

Everything goes through ``nmcli`` (NetworkManager, the default of Raspberry Pi OS Bookworm and later). Changes run
as the user Lauschkiste runs as; where NetworkManager refuses that, they are tried again through ``sudo -n``.
"""

import json
import logging
import os
import re
import shutil
import socket
import subprocess
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Literal, Optional, Set, Tuple

from pydantic import BaseModel

from lauschkiste.plugin_api import OperationError, Plugin, action, query

logger = logging.getLogger('lauschkiste.wifi')

#: Lauschkiste's hotspot service (``lauschctl setup autohotspot``)
HOTSPOT_SERVICE = 'lauschkiste-hotspot.service'
HOTSPOT_PROGRAM = '/usr/local/sbin/lauschkiste-hotspot'
WIFI_TYPE = '802-11-wireless'
#: Joining a network can take a while (DHCP); a wrong password fails sooner
CONNECT_TIMEOUT = 60
QUERY_TIMEOUT = 15
SCAN_TIMEOUT = 25
#: Until NetworkManager lists what a search from the open hotspot found
LIST_DELAY = 3
#: Until the answer to the web app has left the box, before the hotspot is touched
ANSWER_DELAY = 1
#: Seconds between two looks at the connections while the hotspot waits for the word to close
LEAVING_POLL = 15
#: After the network in use was forgotten: seconds between two looks for another way to the box, and until it goes back
FORGET_POLL = 5
FORGET_TIMEOUT = 600
#: A second WiFi interface and a copy of the network's profile, to join a network next to the open hotspot
TRIAL_DEVICE = 'lkjoin'
TRIAL_PROFILE = 'lauschkiste-join'
#: The WiFi channels of the 2.4 GHz band, where the hotspot is
HOTSPOT_CHANNELS = range(1, 14)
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
    """The last try to join a network; the connection to the box can be gone while it runs."""
    ssid: str
    state: Literal['connecting', 'connected', 'failed']
    #: Why it failed, as in the errors of the API (``wifi_password``)
    code: Optional[str] = None
    message: Optional[str] = None


class Leaving(BaseModel):
    """The hotspot is open and waits for ``leave_hotspot`` to close it for a network."""
    ssid: str
    #: IP address of the box on the network, which it has joined already and keeps afterwards. None if the box can only
    #: join it with the hotspot closed.
    address: Optional[str] = None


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
    leaving: Optional[Leaving] = None
    #: The firmware of the WiFi adapter lets no device log in to the hotspot
    hotspot_faulty: bool = False
    #: A network that was to be forgotten and is not, because nobody reached the box without it
    kept: Optional[str] = None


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
    interface_version = '1.2'
    concurrency = 'threadsafe'

    def __init__(self):
        self._lock = threading.Lock()
        self._run: Callable[..., subprocess.CompletedProcess] = subprocess.run
        self._sudo = False
        self._attempt: Optional[Attempt] = None
        self._thread: Optional[threading.Thread] = None
        self._leaving: Optional[Leaving] = None
        self._answered = threading.Event()
        self._leave = True
        self._faulty: Optional[bool] = None
        self._kept: Optional[str] = None
        #: The input a try next to the hotspot refused; entered again, it is tried with the hotspot closed
        self._refused: Optional[Tuple[str, Optional[str]]] = None

    def ready(self) -> None:
        if Path('/sys/class/net', TRIAL_DEVICE).exists():  # left behind when the service ended during a try
            self._end_trial()
            try:
                hotspots = [p for p in self._profiles() if p['hotspot']]
            except OperationError as error:
                logger.warning(f'Could not look for the hotspot: {error.message}')
                return
            for hotspot in hotspots:
                self._reset_hotspot(hotspot)

    # -- nmcli ---------------------------------------------------------------------------------

    @staticmethod
    def installed() -> bool:
        return shutil.which('nmcli') is not None

    def _nmcli(self, *args: str, timeout: float = QUERY_TIMEOUT, secret: Optional[str] = None,
               root: bool = False) -> str:
        """Output of ``nmcli``; an OperationError with its message if it fails. ``secret`` is hidden in messages."""
        attempts = [['sudo', '-n']] if self._sudo or root else [[], ['sudo', '-n']]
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
                self._sudo = self._sudo or (bool(prefix) and not root)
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
            if kind == 'wifi' and device != TRIAL_DEVICE:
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
            if kind != WIFI_TYPE or name == TRIAL_PROFILE:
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

    def _search_from_hotspot(self, device: Optional[str]) -> bool:
        """NetworkManager does not search while the radio is an access point, but many adapters can."""
        try:
            result = self._run(['sudo', '-n', 'iw', 'dev', str(device), 'scan', 'ap-force'], capture_output=True,
                               text=True, errors='replace', timeout=SCAN_TIMEOUT)
        except (OSError, subprocess.SubprocessError) as error:
            logger.debug(f'No search from the hotspot: {error}')
            return False
        return result.returncode == 0

    def _scan_from_hotspot(self, own: Set[str], rescan: bool) -> List[Dict[str, Any]]:
        searched = rescan and self._search_from_hotspot(self._wifi_device()[0])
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

    def _hotspot_faulty(self, device: str) -> bool:
        if self._faulty is None:  # it changes only with a restart
            try:
                result = self._run([HOTSPOT_PROGRAM, 'check', '--device', device], capture_output=True, text=True,
                                   timeout=QUERY_TIMEOUT)
                self._faulty = result.returncode == 0 and result.stdout.startswith('faulty')
            except (OSError, subprocess.SubprocessError):
                self._faulty = False
        return self._faulty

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
                          attempt=self._attempt, leaving=self._leaving,
                          hotspot_faulty=bool(hotspots) and self._hotspot_faulty(device), kept=self._kept)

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
                # The answer does not arrive if this changes the network the web app uses: it reads the attempt then
                self._attempt = Attempt(ssid=ssid, state='connecting')
                try:
                    self._join(ssid, password, hidden, profiles)
                except OperationError as error:
                    self._recover({p['uuid'] for p in profiles}, next((p for p in profiles if p['active']), None))
                    self._attempt = Attempt(ssid=ssid, state='failed', code=error.code, message=error.message)
                    raise
                self._attempt = Attempt(ssid=ssid, state='connected')
            else:
                # Whoever is on the hotspot can lose the connection. The switch runs on its own; the result is kept for
                # when the hotspot is back or the box is reached on the new network.
                self._attempt = Attempt(ssid=ssid, state='connecting')
                status = self.get_status()
                self._thread = threading.Thread(target=self._switch, args=(ssid, password, hidden, hotspot),
                                                name='wifi.switch', daemon=True)
                self._thread.start()
                return status
        return self.get_status()

    @action(path='/leave_hotspot')
    def leave_hotspot(self, leave: bool = True) -> WifiStatus:
        """Close the hotspot for the network in ``leaving``, or give that network up and stay on the hotspot."""
        if self._leaving is None:
            raise OperationError(409, 'not_leaving', 'The hotspot does not wait to be closed for a network')
        status = self.get_status()
        self._leave = leave
        self._answered.set()
        return status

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

    def _prepare(self, ssid: str, password: Optional[str], hidden: bool,
                 profiles: List[Dict[str, Any]]) -> Tuple[str, List[str]]:
        """(UUID of the profile to join with, UUIDs of those it replaces when that works)"""
        saved = [p['uuid'] for p in profiles if p['ssid'] == ssid and not p['hotspot']]
        if saved and not password:
            return saved[0], []
        # Not "device wifi connect": it fails on a network that is saved already or not in the last scan
        return self._add(ssid, password, hidden), saved

    def _activate(self, ssid: str, password: Optional[str], uuid: str, replaced: List[str]) -> None:
        self._nmcli('connection', 'up', 'uuid', uuid, timeout=CONNECT_TIMEOUT, secret=password)
        for old in replaced:
            self._nmcli('connection', 'delete', 'uuid', old)
        logger.info(f"Connected to WiFi '{ssid}'")

    def _join(self, ssid: str, password: Optional[str], hidden: bool, profiles: List[Dict[str, Any]]) -> None:
        self._activate(ssid, password, *self._prepare(ssid, password, hidden, profiles))

    def _switch(self, ssid: str, password: Optional[str], hidden: bool, hotspot: Dict[str, Any]) -> None:
        """Join the network, next to the hotspot if possible, and close that when told to; open it again on failure."""
        time.sleep(ANSWER_DELAY)
        profiles = self._profiles()
        before = {p['uuid'] for p in profiles}
        try:
            uuid, replaced = self._prepare(ssid, password, hidden, profiles)
            try:
                address = self._join_beside(ssid, password, uuid, hotspot)
                leave = self._wait_to_leave(Leaving(ssid=ssid, address=address), hotspot)
            finally:
                self._end_trial()
                self._reset_hotspot(hotspot)
            if not leave:
                self._recover(before, hotspot)
                self._attempt = None
                return
            time.sleep(ANSWER_DELAY)
            self._nmcli('connection', 'down', 'uuid', hotspot['uuid'])
            self._activate(ssid, password, uuid, replaced)
            self._refused = None
            self._attempt = Attempt(ssid=ssid, state='connected')
        except OperationError as error:
            logger.warning(f"Could not join WiFi '{ssid}' from the hotspot: {error.message}")
            self._recover(before, hotspot)
            self._attempt = Attempt(ssid=ssid, state='failed', code=error.code, message=error.message)
        except Exception as error:  # the thread must not end with the hotspot closed
            logger.exception(f"Switching to WiFi '{ssid}' failed")
            self._recover(before, hotspot)
            self._attempt = Attempt(ssid=ssid, state='failed', message=str(error))
        finally:
            self._leaving = None

    def _wait_to_leave(self, leaving: Leaving, hotspot: Dict[str, Any]) -> bool:
        """Keep the hotspot open until ``leave_hotspot`` is called; whether to close it."""
        self._leave = True
        self._answered.clear()
        self._leaving = leaving
        while not self._answered.wait(LEAVING_POLL):
            try:
                if not any(p['uuid'] == hotspot['uuid'] and p['active'] for p in self._profiles()):
                    return True  # closed by someone else
                if leaving.address:
                    address = self._address(TRIAL_DEVICE)
                    if address is None:
                        self._nmcli('connection', 'up', 'id', TRIAL_PROFILE, timeout=CONNECT_TIMEOUT, root=True)
                        address = self._address(TRIAL_DEVICE)
                    self._leaving = leaving = Leaving(ssid=leaving.ssid, address=address or leaving.address)
            except OperationError as error:
                logger.info(f"Waiting to close the hotspot for WiFi '{leaving.ssid}': {error.message}")
        return self._leave

    # -- joining next to the open hotspot ------------------------------------------------------

    def _root(self, *command: str) -> Optional[str]:
        """Output of a command run as root, None if it fails."""
        try:
            result = self._run(['sudo', '-n', *command], capture_output=True, text=True, errors='replace',
                               timeout=QUERY_TIMEOUT)
        except (OSError, subprocess.SubprocessError) as error:
            logger.debug(f'{command[0]}: {error}')
            return None
        return result.stdout if result.returncode == 0 else None

    def _strongest(self, ssid: str) -> Optional[Tuple[str, str]]:
        """(BSSID, channel) of the network where the hotspot can be too, None if it is not seen there"""
        found = [(int(row[3] or 0), row[1], row[2]) for row in terse(self._nmcli(
            '-t', '-f', 'SSID,BSSID,CHAN,SIGNAL', 'device', 'wifi', 'list', '--rescan', 'no'))
            if len(row) >= 4 and row[0] == ssid and row[2].isdigit() and int(row[2]) in HOTSPOT_CHANNELS]
        return max(found)[1:] if found else None

    def _own_mac(self, device: str) -> Optional[str]:
        """The hardware address of the adapter, also while it uses another one."""
        try:
            link = json.loads(self._root('ip', '-j', 'link', 'show', device) or '[]')
        except ValueError:
            return None
        return (link[0].get('permaddr') or link[0].get('address')) if link else None

    def _join_beside(self, ssid: str, password: Optional[str], uuid: str, hotspot: Dict[str, Any]) -> Optional[str]:
        """Join the network on a second interface while the hotspot stays open; the address of the box there.

        None if that is not possible here. Adapters that can do it need both on one channel, and the second interface
        gets the adapter's hardware address, so that the address from the router stays the same afterwards.
        """
        if (ssid, password) == self._refused:
            return None
        self._end_trial()
        device, _state = self._wifi_device()
        target = self._strongest(ssid)
        if target is None and self._search_from_hotspot(device):
            deadline = time.monotonic() + LIST_DELAY
            while (target := self._strongest(ssid)) is None and time.monotonic() < deadline:
                time.sleep(0.3)
        mac = self._own_mac(device) if device else None
        if target is None or mac is None:
            return None
        bssid, channel = target
        first = int(mac[:2], 16)
        other = f'{first ^ (0x04 if first & 0x02 else 0x02):02x}{mac[2:]}'
        # Before the hotspot restarts: its service leaves the WiFi alone as long as the second interface is there
        if self._root('iw', 'dev', device, 'interface', 'add', TRIAL_DEVICE, 'type', 'managed') is None:
            return None
        try:
            self._nmcli('connection', 'modify', '--temporary', 'uuid', hotspot['uuid'], f'{WIFI_TYPE}.channel', channel,
                        f'{WIFI_TYPE}.cloned-mac-address', other)
            self._nmcli('connection', 'up', 'uuid', hotspot['uuid'], timeout=CONNECT_TIMEOUT)
            self._nmcli('device', 'set', TRIAL_DEVICE, 'autoconnect', 'no')
            # As root: another user would copy the profile without its password
            self._nmcli('connection', 'clone', '--temporary', 'uuid', uuid, TRIAL_PROFILE, root=True)
            self._nmcli('connection', 'modify', '--temporary', 'id', TRIAL_PROFILE, 'connection.interface-name',
                        TRIAL_DEVICE, 'connection.autoconnect', 'no', f'{WIFI_TYPE}.cloned-mac-address', mac,
                        f'{WIFI_TYPE}.bssid', bssid, root=True)
            self._nmcli('connection', 'up', 'id', TRIAL_PROFILE, timeout=CONNECT_TIMEOUT, root=True)
            return self._address(TRIAL_DEVICE)
        except OperationError as error:
            if error.code == 'wifi_password':
                self._refused = (ssid, password)
                raise
            logger.info(f"Could not join WiFi '{ssid}' next to the hotspot: {error.message}")
            return None

    def _end_trial(self) -> None:
        if self._root('iw', 'dev', TRIAL_DEVICE, 'info') is None:
            return
        self._root('nmcli', 'connection', 'delete', 'id', TRIAL_PROFILE)
        self._root('iw', 'dev', TRIAL_DEVICE, 'del')

    def _reset_hotspot(self, hotspot: Dict[str, Any]) -> None:
        """Undo the temporary changes of a try. NetworkManager keeps them in a copy that hides the saved profile."""
        try:
            files = dict(row[:2] for row in terse(self._nmcli('-t', '-f', 'UUID,FILENAME', 'connection', 'show'))
                         if len(row) >= 2)
            path = files.get(hotspot['uuid'], '')
            if not path.startswith('/run/'):
                return
            if self._root('grep', '-q', '^shadowed-storage=', path) is not None:
                self._root('rm', '-f', path)
                self._nmcli('connection', 'reload', root=True)
            else:  # it was never saved
                self._nmcli('connection', 'modify', '--temporary', 'uuid', hotspot['uuid'], f'{WIFI_TYPE}.channel', '',
                            f'{WIFI_TYPE}.cloned-mac-address', '')
        except OperationError as error:
            logger.warning(f'The hotspot keeps its channel until NetworkManager restarts: {error.message}')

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
        """Delete a saved network (not the hotspot).

        If the box is reached through it, it only disconnects at first, and the network is still in the answer. It is
        deleted when the box is reached another way; otherwise the box goes back to it.
        """
        with self._lock:
            if self._thread is not None and self._thread.is_alive():
                raise OperationError(409, 'wifi_busy', 'The box is switching networks already')
            self._kept = None
            profile = next((p for p in self._profiles() if p['name'] == name), None)
            if profile is None:
                raise OperationError(404, 'unknown_network', f"No saved network '{name}'")
            if profile['hotspot']:
                raise OperationError(409, 'hotspot', 'The hotspot is not a network to forget; see "Away from home"')
            if profile['active'] and self._cable() is None:
                networks = self.get_networks()
                self._thread = threading.Thread(target=self._forget_last, args=(profile,), name='wifi.forget',
                                                daemon=True)
                self._thread.start()
                return networks
            self._nmcli('connection', 'delete', 'uuid', profile['uuid'])
            logger.info(f"Forgot WiFi '{name}'")
        return self.get_networks()

    def _forget_last(self, profile: Dict[str, Any]) -> None:
        """Disconnect from the network; delete it when the box is reached without it, go back to it otherwise."""
        time.sleep(ANSWER_DELAY)
        deadline = time.monotonic() + FORGET_TIMEOUT
        try:
            self._nmcli('connection', 'down', 'uuid', profile['uuid'])
            while time.monotonic() < deadline:
                time.sleep(FORGET_POLL)
                try:
                    active = [p for p in self._profiles() if p['active']]
                    if any(p['uuid'] == profile['uuid'] for p in active):
                        break  # the hotspot service went back
                    if self._reached(active):
                        self._nmcli('connection', 'delete', 'uuid', profile['uuid'])
                        logger.info(f"Forgot WiFi '{profile['name']}'")
                        return
                except OperationError as error:
                    logger.info(f"Waiting to forget WiFi '{profile['name']}': {error.message}")
            else:
                self._nmcli('connection', 'up', 'uuid', profile['uuid'], timeout=CONNECT_TIMEOUT)
        except Exception as error:
            logger.error(f"Could not forget WiFi '{profile['name']}': {error}")
        self._kept = profile['ssid']
        logger.warning(f"Kept WiFi '{profile['name']}': nobody reached the box without it")

    def _reached(self, active: List[Dict[str, Any]]) -> bool:
        """Whether the box is on a cable or another network, or a device talks to it on its hotspot."""
        if any(not p['hotspot'] for p in active) or self._cable():
            return True
        device, _state = self._wifi_device()
        if not active or device is None:
            return False
        subnet = (self._address(device) or '').rpartition('.')[0]
        try:
            result = self._run(['ip', '-4', 'neigh', 'show', 'dev', device], capture_output=True, text=True,
                               timeout=QUERY_TIMEOUT)
        except (OSError, subprocess.SubprocessError):
            return False
        return bool(subnet) and any(line.startswith(f'{subnet}.') and line.split()[-1] in ('REACHABLE', 'DELAY')
                                    for line in result.stdout.splitlines())
