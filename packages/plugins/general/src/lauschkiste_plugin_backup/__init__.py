"""Backup of the box's configuration to a Nextcloud (or any WebDAV server).

Enable with::

    plugins:
      backup:
        server_url: https://cloud.example.org
        username: ...
        password: ...      # for two-factor login an app password (Nextcloud: Settings, Security)
        folder: Lauschkiste
        schedule: daily

What a backup holds is described in :mod:`lauschkiste_plugin_backup.archive`. Restoring and deleting backups are
plain routes, not operations: operations can also be started from RFID cards.
"""

import logging
import threading
import time
from datetime import datetime, timezone
from typing import List, Literal, Optional

from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

import lauschkiste.common.paths
import lauschkiste.common.statefile as statefile
from lauschkiste.contract import OperationError, Plugin, action, event, query
from lauschkiste_plugin_backup import archive
from lauschkiste_plugin_backup.webdav import WebDavClient, WebDavError, folder_url

logger = logging.getLogger('lauschkiste.backup')

STATE_FILE = 'cache/backup_state.json'
CHECK_EVERY_SEC = 300.0
RETRY_AFTER_SEC = 3600.0
INTERVALS = {'daily': 86400.0, 'weekly': 7 * 86400.0}


class BackupSettings(BaseModel):
    server_url: str = Field('', title='Nextcloud address',
                            description='e.g. https://cloud.example.org (the WebDAV address is derived from it)')
    username: str = Field('', title='User name')
    password: str = Field('', title='Password', json_schema_extra={'secret': True},
                          description='With two-factor login use an app password (Nextcloud: Settings, Security). '
                                      'Leave empty to keep the current one.')
    folder: str = Field('Lauschkiste', title='Folder', description='In the files of that user; created if missing')
    webdav_url: str = Field('', title='WebDAV address (other servers)',
                            description='Instead of the Nextcloud address, the full address of a WebDAV folder')
    verify_tls: bool = Field(True, title='Check the server certificate',
                             description='Switch off only for a server with a self-signed certificate in your own network')
    schedule: Literal['off', 'daily', 'weekly'] = Field('off', title='Back up automatically')
    keep_last: int = Field(10, ge=1, le=365, title='Backups to keep',
                           description='Older backups of this box are deleted from the server after a new one succeeds')


class BackupInfo(BaseModel):
    name: str
    size: int
    modified: Optional[str] = None
    host: Optional[str] = None
    own: bool = False


class BackupStatus(BaseModel):
    configured: bool
    running: bool = False
    last_attempt: Optional[str] = None
    last_success: Optional[str] = None
    last_name: Optional[str] = None
    last_error: Optional[str] = None


class BackupFinished(BaseModel):
    ok: bool
    name: Optional[str] = None
    error: Optional[str] = None


class RestoreRequest(BaseModel):
    name: str
    config: bool = Field(True, description='Also restore the main configuration (lauschkiste.yaml)')


class RestoreResult(BaseModel):
    restored: List[str]
    restart_required: bool = True


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


class Backup(Plugin):
    """Back up the configuration, cards and playlists to a Nextcloud, and restore them from there."""

    name = 'backup'
    title = 'Backup (Nextcloud)'
    interface_version = '1.0'
    settings = BackupSettings

    finished = event('finished', BackupFinished)

    def __init__(self):
        self._ctx = None
        self._run_lock = threading.Lock()
        self._stopped = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._state = {}

    def start(self, ctx) -> None:
        self._ctx = ctx
        self._state = statefile.read_json(lauschkiste.common.paths.resolve(STATE_FILE))
        self._thread = threading.Thread(target=self._schedule_loop, name='backup-schedule', daemon=True)
        self._thread.start()

    def stop(self):
        self._stopped.set()
        return [self._thread] if self._thread else []

    def settings_changed(self, changed) -> bool:
        return True

    # -- the server -----------------------------------------------------------------------------

    def _configured(self) -> bool:
        return bool(self._url())

    def _url(self) -> str:
        config = self._ctx.config
        return folder_url(config.get('server_url', default=''), config.get('username', default=''),
                          config.get('folder', default='Lauschkiste'), config.get('webdav_url', default=''))

    def _client(self) -> WebDavClient:
        if not self._configured():
            raise OperationError(409, 'backup_not_configured', 'Set the Nextcloud address and user name first')
        config = self._ctx.config
        try:
            return WebDavClient(self._url(), config.get('username', default=''), config.get('password', default=''),
                                verify=bool(config.get('verify_tls', default=True)))
        except WebDavError as error:
            raise OperationError(409, 'backup_not_configured', str(error)) from None

    @staticmethod
    def _failed(error: WebDavError) -> OperationError:
        return OperationError(502, 'webdav_failed', str(error))

    def _save_state(self, **values) -> None:
        self._state.update(values)
        try:
            statefile.write_json(lauschkiste.common.paths.resolve(STATE_FILE), self._state)
        except OSError as error:
            logger.warning(f"Could not save the backup state: {error}")

    # -- operations -----------------------------------------------------------------------------

    @query(path='/status')
    def status(self) -> BackupStatus:
        """Whether a server is set up and how the last backup went."""
        state = self._state
        return BackupStatus(configured=self._configured(), running=self._run_lock.locked(),
                            last_attempt=state.get('last_attempt'), last_success=state.get('last_success'),
                            last_name=state.get('last_name'), last_error=state.get('last_error'))

    @action(path='/check')
    def check_connection(self) -> BackupStatus:
        """Try the login and create the folder on the server if it is missing."""
        client = self._client()
        try:
            client.check()
        except WebDavError as error:
            raise self._failed(error) from None
        return self.status()

    @query(path='/backups')
    def list_backups(self) -> List[BackupInfo]:
        """The backups on the server (of every box that uses the folder), newest first."""
        try:
            entries = self._client().list()
        except WebDavError as error:
            raise self._failed(error) from None
        host = archive.host_name()
        found = [BackupInfo(name=entry.name, size=entry.size, modified=entry.modified, host=archive.host_of(entry.name),
                            own=archive.host_of(entry.name) == host)
                 for entry in entries if archive.NAME_RE.match(entry.name)]
        return sorted(found, key=lambda info: info.name.rsplit('-', 1)[-1], reverse=True)

    @action(path='/run')
    def backup_now(self) -> BackupInfo:
        """Back up the configuration, cards and playlists now."""
        client = self._client()
        if not self._run_lock.acquire(blocking=False):
            raise OperationError(409, 'backup_running', 'A backup is already running')
        try:
            return self._backup(client)
        finally:
            self._run_lock.release()

    def _backup(self, client: WebDavClient) -> BackupInfo:
        name = archive.archive_name()
        self._save_state(last_attempt=_now())
        try:
            data = archive.build()
            client.make_folders()
            client.put(name, data)
            self._prune(client)
        except WebDavError as error:
            self._save_state(last_error=str(error))
            self._ctx.publish(self.finished, BackupFinished(ok=False, error=str(error)))
            logger.error(f"Backup failed: {error}")
            raise self._failed(error) from None
        self._save_state(last_success=_now(), last_name=name, last_error=None)
        self._ctx.publish(self.finished, BackupFinished(ok=True, name=name))
        logger.info(f"Backed up to '{name}' ({len(data)} bytes)")
        return BackupInfo(name=name, size=len(data), modified=_now(), host=archive.host_name(), own=True)

    def _prune(self, client: WebDavClient) -> None:
        keep = int(self._ctx.config.get('keep_last', default=10))
        host = archive.host_name()
        own = [entry.name for entry in client.list() if archive.NAME_RE.match(entry.name)
               and archive.host_of(entry.name) == host]
        for name in archive.prune(own, keep):
            try:
                client.delete(name)
            except WebDavError as error:
                logger.warning(f"Could not delete the old backup '{name}': {error}")

    # -- the schedule ---------------------------------------------------------------------------

    def _schedule_loop(self) -> None:
        while not self._stopped.wait(CHECK_EVERY_SEC):
            try:
                if self._due():
                    self.backup_now()
            except OperationError as error:
                logger.warning(f"Scheduled backup failed: {error.message}")
            except Exception:
                logger.exception("Scheduled backup failed")

    def _due(self, now: Optional[float] = None) -> bool:
        interval = INTERVALS.get(self._ctx.config.get('schedule', default='off'))
        if interval is None or not self._configured():
            return False
        now = time.time() if now is None else now
        last_success, last_attempt = (_epoch(self._state.get(key)) for key in ('last_success', 'last_attempt'))
        if now - last_success < interval:
            return False
        return now - last_attempt >= RETRY_AFTER_SEC

    # -- routes that cards can't reach ----------------------------------------------------------

    def extra_routes(self, router) -> None:
        def refuse(error: OperationError):
            return JSONResponse(status_code=error.status, content={'error': {'code': error.code, 'message': error.message}})

        @router.post('/api/v1/backup/restore', tags=['backup'])
        def restore(body: RestoreRequest):
            """Restore the files of a backup on the server; the current ones are saved locally first.

            Lauschkiste must be restarted afterwards for everything to take effect."""
            try:
                client = self._client()
                archive.check_name(body.name)
                try:
                    data = client.get(body.name)
                except WebDavError as error:
                    raise self._failed(error) from None
                with self._run_lock:
                    restored = archive.restore(data, config=body.config)
                return RestoreResult(restored=restored)
            except OperationError as error:
                return refuse(error)

        @router.delete('/api/v1/backup/backups/{name}', tags=['backup'])
        def delete(name: str):
            """Delete a backup from the server."""
            try:
                archive.check_name(name)
                try:
                    self._client().delete(name)
                except WebDavError as error:
                    raise self._failed(error) from None
                return {'deleted': name}
            except OperationError as error:
                return refuse(error)


def _epoch(value: Optional[str]) -> float:
    try:
        return datetime.fromisoformat(value).timestamp() if value else 0.0
    except ValueError:
        return 0.0
