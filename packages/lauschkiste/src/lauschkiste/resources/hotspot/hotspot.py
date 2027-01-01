#!/usr/bin/env python3
"""Open the machine's own WiFi while no known network is in reach, and leave it when one is back.

NetworkManager does the work; this program decides when. It needs a saved access point profile, Python and ``iw``,
runs as root, and does not depend on Lauschkiste:

    hotspot watch   the service: opens and closes the hotspot
    hotspot open    open it now and keep it open until "close", a joined network or a restart
    hotspot close   close it and go back to the known networks
    hotspot status  what the WiFi does now
    hotspot check   whether devices can log in with the firmware of this adapter: "ok" or "faulty: ..."
"""

import argparse
import logging
import os
import re
import subprocess
import sys
import time
from pathlib import Path

logger = logging.getLogger('hotspot')

#: Seconds between two looks at the state of the WiFi
POLL = 15
#: Seconds without a connection before the hotspot opens
GRACE = 45
#: Seconds between two looks for known networks while the hotspot is open
LOOK = 180
#: Seconds before a network that could not be joined is tried again
RETRY = 900
#: Joining a network takes up to this long
JOIN_TIMEOUT = 60

KEEP_OPEN = Path('/run/lauschkiste-hotspot.open')


def split_terse(line):
    """Fields of a line of ``nmcli -t``: separated by ``:``, with ``\\:`` and ``\\\\`` escaped."""
    return [re.sub(r'\\(.)', r'\1', field) for field in re.findall(r'(?:^|:)((?:\\.|[^:\\])*)', line)]


def scanned_ssids(output):
    """The network names in the output of ``iw scan``, which writes special bytes as ``\\xNN``."""
    names = set()
    for raw in re.findall(r'^\s*SSID: (.+)$', output, re.MULTILINE):
        data = re.sub(rb'\\x([0-9a-f]{2})', lambda m: bytes([int(m[1], 16)]), raw.encode())
        names.add(data.decode(errors='replace'))
    return names


def radio(device):
    """The adapter a WiFi interface belongs to."""
    return os.path.realpath(f'/sys/class/net/{device}/phy80211')


def login_problem(device, run=subprocess.run):
    """Why no device could log in to a hotspot of this adapter, None if nothing is known against it.

    The firmware of Broadcom adapters announces the hotspot itself. Without management frame protection (the cipher
    CMAC) it leaves out PSK-SHA256, which wpa_supplicant names during the login: devices take that for an attack and
    report a wrong password.
    """
    if os.path.basename(os.path.realpath(f'/sys/class/net/{device}/device/driver')) != 'brcmfmac':
        return None
    try:
        result = run(['iw', 'phy', os.path.basename(radio(device)), 'info'], capture_output=True, text=True,
                     errors='replace', timeout=10,
                     env={**os.environ, 'PATH': f"{os.environ.get('PATH', '')}:/usr/sbin:/sbin"})
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0 or 'CCMP' not in result.stdout or 'CMAC' in result.stdout:
        return None
    return f'the WiFi firmware of {device} is too old, devices cannot log in to a hotspot'


class Hotspot:
    def __init__(self, profile, device, run=subprocess.run, clock=time.monotonic, keep_open=KEEP_OPEN):
        self.profile = profile
        self.device = device
        self.keep_open = keep_open
        self._run = run
        self._clock = clock
        self._offline_since = None
        self._next_look = 0.0
        #: UUID of a network that could not be joined -> when to try it again
        self._retry = {}

    # -- commands ------------------------------------------------------------------------------

    def _command(self, *args, timeout=30):
        """Output of a command, None if it fails."""
        try:
            result = self._run(list(args), capture_output=True, text=True, errors='replace', timeout=timeout,
                               env={**os.environ, 'LC_ALL': 'C.UTF-8'})
        except (OSError, subprocess.TimeoutExpired) as error:
            logger.warning(f'{args[0]}: {error}')
            return None
        return result.stdout if result.returncode == 0 else None

    def _rows(self, *args):
        return [split_terse(line) for line in (self._command('nmcli', '-t', *args) or '').splitlines() if line]

    def state(self):
        """(state of the WiFi device, its connection, whether a cable is connected)"""
        state, connection, wired = 'unknown', '', False
        for row in self._rows('-f', 'DEVICE,TYPE,STATE,CONNECTION', 'device'):
            if len(row) < 4:
                continue
            if row[0] == self.device:
                state, connection = row[2], row[3]
            elif row[1] == 'ethernet' and row[2] == 'connected':
                wired = True
        return state, connection, wired

    def joining(self):
        """Whether another program joins a network on a second interface of this adapter, next to the hotspot."""
        return any(len(row) > 1 and row[1] == 'wifi' and row[0] != self.device and radio(row[0]) == radio(self.device)
                   for row in self._rows('-f', 'DEVICE,TYPE', 'device'))

    def clients(self):
        """How many devices are on the hotspot."""
        return len(re.findall(r'^Station ', self._command('iw', 'dev', self.device, 'station', 'dump') or '',
                              re.MULTILINE))

    def networks(self):
        """The saved networks NetworkManager may join by itself, the preferred one first."""
        found = []
        for row in self._rows('-f', 'UUID,TYPE,AUTOCONNECT,AUTOCONNECT-PRIORITY', 'connection', 'show'):
            if len(row) < 4 or row[1] != '802-11-wireless' or row[2] != 'yes':
                continue
            details = {r[0]: r[1] for r in self._rows(
                '-f', '802-11-wireless.ssid,802-11-wireless.mode,802-11-wireless.hidden',
                'connection', 'show', 'uuid', row[0]) if len(r) > 1}
            if details.get('802-11-wireless.mode') == 'infrastructure':
                found.append({'uuid': row[0], 'ssid': details.get('802-11-wireless.ssid', ''),
                              'hidden': details.get('802-11-wireless.hidden') == 'yes', 'priority': int(row[3] or 0)})
        return sorted(found, key=lambda network: -network['priority'])

    # -- hotspot -------------------------------------------------------------------------------

    def open(self):
        opened = self._command('nmcli', 'connection', 'up', 'id', self.profile, timeout=JOIN_TIMEOUT) is not None
        now = self._clock()
        self._next_look = now + LOOK
        self._offline_since = None if opened else now
        if opened:
            logger.info('The hotspot is open')
        else:
            logger.error('The hotspot could not be opened')
        return opened

    def close(self):
        return self._command('nmcli', 'connection', 'down', 'id', self.profile) is not None

    def look_for_networks(self):
        """Leave the hotspot for a known network in reach; open it again if none can be joined."""
        now = self._clock()
        self._next_look = now + LOOK
        known = [n for n in self.networks() if self._retry.get(n['uuid'], now) <= now]
        if not known:
            return
        output = self._command('iw', 'dev', self.device, 'scan', 'ap-force')
        if output is not None:
            seen = scanned_ssids(output)
            known = [n for n in known if n['hidden'] or n['ssid'] in seen]
            if not known:
                return
            self.close()
        else:
            # Not every adapter can search while it is an access point: close the hotspot for it, but rarely
            self.close()
            seen = {row[0] for row in self._rows('-f', 'SSID', 'device', 'wifi', 'list', 'ifname', self.device,
                                                 '--rescan', 'yes')}
            known = [n for n in known if n['hidden'] or n['ssid'] in seen]
        for network in known:
            if self._command('nmcli', 'connection', 'up', 'uuid', network['uuid'], timeout=JOIN_TIMEOUT) is not None:
                logger.info(f"Back on '{network['ssid']}'")
                self._retry.clear()
                return
            logger.warning(f"'{network['ssid']}' is in reach but could not be joined")
            self._retry[network['uuid']] = self._clock() + RETRY
        self.open()
        if output is None:
            self._next_look = self._clock() + RETRY

    def tick(self):
        state, connection, wired = self.state()
        now = self._clock()
        if connection == self.profile:
            self._offline_since = None
            if (now >= self._next_look and not self.keep_open.exists() and self.clients() == 0
                    and not self.joining()):
                self.look_for_networks()
        elif state.startswith('connected'):
            self._offline_since = None
            self.keep_open.unlink(missing_ok=True)
        elif state == 'disconnected' and not wired:
            if self._offline_since is None:
                self._offline_since = now
            elif now - self._offline_since >= GRACE:
                logger.info('No known network')
                self.open()
        elif not state.startswith('connecting'):
            # Switched off, not managed by NetworkManager, or reachable by cable
            self._offline_since = None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('command', choices=('watch', 'open', 'close', 'status', 'check'))
    parser.add_argument('--profile', default='Lauschkiste_Hotspot', help='name of the NetworkManager profile')
    parser.add_argument('--device', default='wlan0', help='the WiFi device')
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format='%(message)s', stream=sys.stdout)
    if args.command == 'check':
        problem = login_problem(args.device)
        print(f'faulty: {problem}' if problem else 'ok')
        return 0
    hotspot = Hotspot(args.profile, args.device)

    if args.command == 'status':
        state, connection, _wired = hotspot.state()
        print(f"{args.device}: {state} {connection}".rstrip())
        if connection == args.profile:
            print(f"hotspot open, {hotspot.clients()} device(s) on it" + (
                ', stays open' if hotspot.keep_open.exists() else ''))
        return 0
    if os.geteuid() != 0:
        parser.error('needs root (sudo)')
    if args.command == 'open':
        hotspot.keep_open.touch()
        return 0 if hotspot.open() else 1
    if args.command == 'close':
        hotspot.keep_open.unlink(missing_ok=True)
        return 0 if hotspot.close() else 1
    problem = login_problem(args.device)
    if problem:
        logger.error(problem[0].upper() + problem[1:])
    while True:
        try:
            hotspot.tick()
        except Exception:
            logger.exception('Looking after the WiFi failed')
        time.sleep(POLL)


if __name__ == '__main__':
    sys.exit(main())
