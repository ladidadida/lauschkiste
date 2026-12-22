"""Runs go-librespot as a child process: writes its configuration, starts it, restarts it when it ends."""

import json
import logging
import shutil
import subprocess
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

import lauschkiste.common.paths

logger = logging.getLogger('lauschkiste.spotify')

RESTART_AFTER_SEC = 5.0
STOP_TIMEOUT_SEC = 5.0
BITRATES = (96, 160, 320)


def receiver_config(*, device_name: str, port: int, audio_backend: str, audio_device: str, bitrate: int,
                    initial_volume: int) -> Dict[str, Any]:
    """The go-librespot configuration: discoverable from the Spotify app (zeroconf), control only on this machine."""
    config: Dict[str, Any] = {
        'device_name': device_name,
        'device_type': 'speaker',
        'audio_backend': audio_backend,
        'bitrate': bitrate if bitrate in BITRATES else 160,
        'initial_volume': max(0, min(100, int(initial_volume))),
        'volume_steps': 100,
        # the box is a speaker for kids: the volume setting counts at every start, and nothing plays on after a
        # playlist has ended
        'ignore_last_volume': True,
        'disable_autoplay': True,
        # the login stays after the phone has gone, so that a card works after a restart of the box
        # lets the library list the tracks of a playlist or album (names, covers, durations)
        'metadata': {'enabled': True, 'context_sweep': True, 'max_tracks': 300},
        'credentials': {'type': 'zeroconf', 'zeroconf': {'persist_credentials': True}},
        'server': {'enabled': True, 'address': '127.0.0.1', 'port': int(port)},
    }
    if audio_device:
        config['audio_device'] = audio_device
    return config


def find_binary(name: str) -> Optional[str]:
    """The receiver program: a path as given, else the one `lauschctl setup spotify` installed below the home
    (``bin/``), else one on the PATH."""
    if '/' in name:
        return name if Path(name).expanduser().is_file() else None
    installed = lauschkiste.common.paths.resolve('bin') / name
    return str(installed) if installed.is_file() else shutil.which(name)


class Receiver:
    """The supervised go-librespot process."""

    def __init__(self, binary: str, directory: Path):
        self.binary = binary
        self.directory = directory
        self.error: Optional[str] = None
        self._process: Optional[subprocess.Popen] = None
        self._stopped = threading.Event()
        self._thread: Optional[threading.Thread] = None

    def found(self) -> bool:
        return find_binary(self.binary) is not None

    def start(self, config: Dict[str, Any]) -> bool:
        """Write the configuration and start supervising; False (with ``error`` set) if the binary is missing."""
        path = find_binary(self.binary)
        if path is None:
            self.error = f"'{self.binary}' (go-librespot) is not installed"
            logger.warning(self.error)
            return False
        self.directory.mkdir(parents=True, exist_ok=True)
        (self.directory / 'config.yml').write_text(json.dumps(config, indent=2))  # JSON is YAML
        self.error = None
        self._stopped.clear()
        self._thread = threading.Thread(target=self._run, args=(path,), name='spotify-receiver', daemon=True)
        self._thread.start()
        return True

    def _command(self, path: str) -> List[str]:
        return [path, '--config_dir', str(self.directory)]

    def _run(self, path: str) -> None:
        while not self._stopped.is_set():
            try:
                self._process = subprocess.Popen(self._command(path), stdout=subprocess.DEVNULL,
                                                 stderr=subprocess.DEVNULL)
                logger.info(f"Started the Spotify receiver (pid {self._process.pid})")
                code = self._process.wait()
            except OSError as error:
                self.error = f"Could not start '{path}': {error}"
                logger.error(self.error)
                code = None
            if self._stopped.is_set():
                return
            if code is not None:
                self.error = f"The Spotify receiver ended with code {code}"
                logger.warning(f"{self.error}; starting it again")
            self._stopped.wait(RESTART_AFTER_SEC)

    def stop(self) -> None:
        self._stopped.set()
        process = self._process
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(STOP_TIMEOUT_SEC)
            except subprocess.TimeoutExpired:
                process.kill()
        if self._thread is not None:
            self._thread.join(STOP_TIMEOUT_SEC)
        self._process = None
