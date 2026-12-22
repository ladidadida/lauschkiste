"""The backup archive: which files of the box it holds, building it, and restoring from it safely.

An archive is a ``.tar.gz`` with a ``manifest.json`` (format, creation time, host and the SHA-256 of every file)
and the files below the home directory: ``settings/*.yaml|json`` and ``playlists/``. Not part of it: secrets
(``settings/secrets.yaml``), the library index and the cache (they can be rebuilt), the music itself, and
status files that only describe the running player.
"""

import hashlib
import io
import json
import logging
import os
import posixpath
import re
import socket
import tarfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional

from ruamel.yaml import YAML

import lauschkiste.common.paths as paths
from lauschkiste.contract import OperationError

logger = logging.getLogger('lauschkiste.backup')

FORMAT = 1
MANIFEST = 'manifest.json'
CONFIG_FILE = f'settings/{paths.CONFIG_FILE}'
ROOTS = ('settings', 'playlists')
SETTINGS_SUFFIXES = ('.yaml', '.yml', '.json')
NEVER = {'settings/secrets.yaml'}
MAX_FILE_BYTES = 64 * 1024 * 1024
PRE_RESTORE_KEEP = 3
NAME_RE = re.compile(r'^lauschkiste-[A-Za-z0-9._-]+\.tar\.gz$')


def host_name() -> str:
    return re.sub(r'[^A-Za-z0-9_-]+', '-', socket.gethostname()).strip('-') or 'box'


def archive_name(now: Optional[datetime] = None) -> str:
    stamp = (now or datetime.now(timezone.utc)).strftime('%Y%m%dT%H%M%SZ')
    return f'lauschkiste-{host_name()}-{stamp}.tar.gz'


def host_of(name: str) -> Optional[str]:
    """The host an archive name says it came from."""
    match = re.match(r'^lauschkiste-(.+)-\d{8}T\d{6}Z\.tar\.gz$', name)
    return match.group(1) if match else None


def check_name(name: str) -> str:
    if not NAME_RE.match(name or ''):
        raise OperationError(422, 'invalid_backup_name', f"'{name}' is not the name of a backup")
    return name


def wanted(name: str) -> bool:
    """Whether a file (path relative to the home, with ``/``) belongs in a backup."""
    parts = name.split('/')
    if name in NEVER or parts[0] not in ROOTS or name.endswith('.part') or '.tmp' in parts[-1]:
        return False
    if parts[0] == 'settings':
        return len(parts) == 2 and name.endswith(SETTINGS_SUFFIXES) and 'status' not in parts[1]
    return True


def safe_name(name: str) -> bool:
    """A member name that stays below the home: relative, normalized, no ``..``."""
    return bool(name) and not name.startswith('/') and posixpath.normpath(name) == name and '..' not in name.split('/')


def collect(home: Optional[Path] = None) -> Dict[str, Path]:
    """The files of this box a backup holds, by their name in the archive."""
    home = home or paths.home()
    found: Dict[str, Path] = {}
    for root in ROOTS:
        base = home / root
        if not base.is_dir():
            continue
        for path in sorted(base.rglob('*')):
            if path.is_file() and not path.is_symlink():
                name = path.relative_to(home).as_posix()
                if wanted(name):
                    found[name] = path
    return found


def build(home: Optional[Path] = None, now: Optional[datetime] = None) -> bytes:
    """The archive of this box as bytes."""
    files = collect(home)
    contents = {name: path.read_bytes() for name, path in files.items()}
    created = (now or datetime.now(timezone.utc)).isoformat(timespec='seconds')
    manifest = {'format': FORMAT, 'created': created, 'host': host_name(), 'lauschkiste': _version(),
                'files': {name: hashlib.sha256(data).hexdigest() for name, data in contents.items()}}
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode='w:gz') as tar:
        _add(tar, MANIFEST, json.dumps(manifest, indent=2).encode(), time.time())
        for name, data in contents.items():
            _add(tar, name, data, files[name].stat().st_mtime)
    return buffer.getvalue()


def _add(tar: tarfile.TarFile, name: str, data: bytes, mtime: float) -> None:
    info = tarfile.TarInfo(name)
    info.size, info.mtime, info.mode = len(data), int(mtime), 0o600
    tar.addfile(info, io.BytesIO(data))


def _version() -> str:
    try:
        from importlib.metadata import version
        return version('lauschkiste-core')
    except Exception:
        return ''


def read(data: bytes) -> Dict[str, bytes]:
    """The verified files of an archive by name (without the manifest); raises OperationError if it is not a
    backup of this format, was altered, or holds names or files it must not."""
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as tar:
            members = {}
            for member in tar.getmembers():
                if not member.isfile() or not safe_name(member.name):
                    raise OperationError(422, 'invalid_backup', f"The archive holds an unexpected entry '{member.name}'")
                if member.size > MAX_FILE_BYTES:
                    raise OperationError(422, 'invalid_backup', f"'{member.name}' in the archive is too large")
                members[member.name] = tar.extractfile(member).read()
    except (tarfile.TarError, EOFError, OSError) as error:
        raise OperationError(422, 'invalid_backup', f'Not a backup archive: {error}') from None
    try:
        manifest = json.loads(members.pop(MANIFEST))
        files = manifest['files']
        if manifest['format'] != FORMAT:
            raise OperationError(422, 'unsupported_backup', f"Backup format {manifest['format']} is not supported "
                                                            f"(this version reads format {FORMAT})")
    except (KeyError, ValueError, TypeError):
        raise OperationError(422, 'invalid_backup', 'The archive has no valid manifest') from None
    if set(files) != set(members):
        raise OperationError(422, 'invalid_backup', 'The files in the archive do not match its manifest')
    for name, data in members.items():
        if not wanted(name):
            raise OperationError(422, 'invalid_backup', f"The archive holds '{name}', which a backup never contains")
        if hashlib.sha256(data).hexdigest() != files[name]:
            raise OperationError(422, 'invalid_backup', f"'{name}' does not match its checksum")
    return members


def check_parses(name: str, data: bytes) -> None:
    try:
        if name.endswith('.json'):
            json.loads(data)
        elif name.endswith(('.yaml', '.yml')):
            YAML(typ='safe').load(data.decode())
    except Exception as error:
        raise OperationError(422, 'invalid_backup', f"'{name}' in the backup can't be read: {error}") from None


def restore(data: bytes, home: Optional[Path] = None, config: bool = True) -> List[str]:
    """Write the files of an archive into the home, after saving the current ones to ``backups/pre-restore-*``.

    ``config=False`` leaves the main configuration alone (e.g. when restoring onto other hardware).
    Nothing is written unless every file in the archive checks out. Returns the names written."""
    home = home or paths.home()
    files = {name: content for name, content in read(data).items() if config or name != CONFIG_FILE}
    for name, content in files.items():
        check_parses(name, content)
    _save_current(home)
    for name, content in files.items():
        _write(home / name, content)
    logger.info(f"Restored {len(files)} files from a backup")
    return sorted(files)


def _save_current(home: Path) -> None:
    folder = home / 'backups'
    folder.mkdir(parents=True, exist_ok=True)
    _write(folder / f"pre-restore-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.tar.gz", build(home))
    for old in sorted(folder.glob('pre-restore-*.tar.gz'))[:-PRE_RESTORE_KEEP]:
        old.unlink(missing_ok=True)


def _write(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.tmp')
    temporary.write_bytes(content)
    os.replace(temporary, path)


def prune(names: Iterable[str], keep: int) -> List[str]:
    """Of backup names (newest sort last), the ones beyond the newest ``keep``."""
    ordered = sorted(names)
    return ordered[:-keep] if keep > 0 else []
