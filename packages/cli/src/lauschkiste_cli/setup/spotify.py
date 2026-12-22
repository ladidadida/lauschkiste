"""The Spotify Connect receiver (go-librespot) for the spotify plugin, installed by `lauschctl setup spotify`.

The release is pinned together with the SHA-256 of each archive, so that what gets installed is what was looked at,
not whatever the download address serves later. To update: set VERSION and the digests from the GitHub release.
"""

import hashlib
import io
import json
import subprocess
import tarfile
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import lauschkiste.common.paths
from lauschkiste_cli.setup.system import SetupError, System

VERSION = 'v0.10.8'
BASE = f'https://github.com/devgianlu/go-librespot/releases/download/{VERSION}/'
#: variant -> (archive, sha256)
ARCHIVES: Dict[str, Tuple[str, str]] = {
    'x86_64': ('go-librespot_linux_x86_64.tar.gz',
               'e6998d8b8f37d759f649677f67559988e6a1bef858b7ed16a1efb9cb2e6c817e'),
    'arm64': ('go-librespot_linux_arm64.tar.gz',
              'eb479598e2fc42654c10541621bb4762d20f3af751d9fe528836b63faa0a6444'),
    'armv6': ('go-librespot_linux_armv6.tar.gz',
              'ad373b8a3d20692c423ba9270af7584c4d643ba15efe357a8367210bdba2e455'),
    'armv6_rpi': ('go-librespot_linux_armv6_rpi.tar.gz',
                  '78b5ce590013c8823390bd00b8cc3bafd1346fc672768a95e04afdcfdc4c1b66'),
}
#: Where the plugin looks first (relative to the home); keep in step with ``lauschkiste_plugin_spotify.process``
BINARY = 'bin/go-librespot'
RECORD = 'bin/go-librespot.json'
DOWNLOAD_TIMEOUT_SEC = 120
MAX_BYTES = 64 * 1024 * 1024


def binary_path() -> Path:
    return lauschkiste.common.paths.resolve(BINARY)


def variants(system: System) -> List[str]:
    """The builds that suit this machine, the most likely one first; empty if there is none."""
    architecture = system.architecture()
    if architecture in ('x86_64', 'arm64'):
        return [architecture]
    if architecture in ('armv6', 'armv7'):
        # the 32 bit builds are for the ARMv6 of the Pi Zero and run on later 32 bit boards too; the "rpi" one is
        # built with the Raspberry Pi toolchain (its C library)
        pi = 'Raspberry Pi' in (system.read('/proc/device-tree/model') or '')
        return ['armv6_rpi', 'armv6'] if pi else ['armv6', 'armv6_rpi']
    return []


def download(url: str) -> bytes:
    """The bytes at ``url`` (https only, size limited); tests replace this."""
    if not url.startswith('https://'):
        raise SetupError(f"refusing to download {url}")
    request = urllib.request.Request(url, headers={'User-Agent': 'lauschctl'})
    with urllib.request.urlopen(request, timeout=DOWNLOAD_TIMEOUT_SEC) as response:
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise SetupError(f"{url} is bigger than expected")
    return data


def program_from(archive: bytes) -> bytes:
    """The ``go-librespot`` program of the release archive (only that one file is read, nothing is extracted)."""
    with tarfile.open(fileobj=io.BytesIO(archive), mode='r:gz') as tar:
        for member in tar.getmembers():
            if member.isfile() and member.name.split('/')[-1] == 'go-librespot':
                stream = tar.extractfile(member)
                if stream is not None:
                    return stream.read()
    raise SetupError("the archive holds no go-librespot program")


def runs(path: Path) -> bool:
    """Does the program start on this machine (right processor, libraries present)? Its exit code is not used."""
    try:
        result = subprocess.run([str(path), '--help'], capture_output=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return False
    return result.returncode not in (126, 127)


def installed_record() -> Optional[Dict[str, str]]:
    try:
        record = json.loads(lauschkiste.common.paths.resolve(RECORD).read_text())
    except (OSError, ValueError):
        return None
    return record if isinstance(record, dict) else None


def current() -> bool:
    """Is the pinned version installed?"""
    record = installed_record()
    return binary_path().is_file() and bool(record) and record.get('version') == VERSION


def install(system: System) -> str:
    """Download, verify and install the build that runs on this machine; returns its variant."""
    candidates = variants(system)
    if not candidates:
        raise SetupError(f"there is no go-librespot build for '{system.architecture()}'")
    problems = []
    for variant in candidates:
        name, digest = ARCHIVES[variant]
        data = download(BASE + name)
        if hashlib.sha256(data).hexdigest() != digest:
            raise SetupError(f"{name} does not match the checksum this version of Lauschkiste expects; not installed")
        target = binary_path()
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_name(target.name + '.new')
        temporary.write_bytes(program_from(data))
        temporary.chmod(0o755)
        if not runs(temporary):
            temporary.unlink()
            problems.append(variant)
            continue
        temporary.replace(target)
        lauschkiste.common.paths.resolve(RECORD).write_text(
            json.dumps({'version': VERSION, 'variant': variant, 'sha256': digest}, indent=2))
        return variant
    raise SetupError(f"go-librespot ({', '.join(problems)}) does not run on this machine; for the sound output it needs "
                     f"the ALSA library (libasound2)")
