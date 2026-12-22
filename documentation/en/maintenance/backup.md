# Backing up to a Nextcloud

The *Backup* plugin copies the box's settings, cards and playlists to your Nextcloud (or another WebDAV server), by hand
or on a schedule. If the SD card dies, a new box gets everything back from there.

## What is in a backup

- the settings (`settings/*.yaml` and `*.json`: configuration, cards, podcast subscriptions, radio stations, positions)
- the playlists

Not in it: the music and audiobooks themselves, the library index and the cache (the box rebuilds them), and
`secrets.yaml` with passwords and API keys. After a restore on a new box you enter those again in the settings.

## Setting up

1. In Nextcloud, create an app password: *Settings, Security, Devices & sessions*, name it "Lauschkiste". With two-factor
   login this is required; without it, it is still safer than your real password.
2. Enable the plugin: `lauschctl plugin enable backup`, then restart Lauschkiste.
3. In the web app under *Settings*, *Backup (Nextcloud)*: enter the Nextcloud address (`https://cloud.example.org`), your
   user name, the app password and a folder (default `Lauschkiste`; it is created if it does not exist).
4. Pick *Back up automatically*: daily or weekly. *Backups to keep* says how many of this box's backups stay on the server.

Another WebDAV server (ownCloud, Synology, ...): put the full address of a WebDAV folder into *WebDAV address*.

## Using it

In the web app, the *Backup (Nextcloud)* settings page has the buttons *Test connection* (tries the login and creates the
folder) and *Back up now*, and lists the backups on the server. Save the settings first. Restoring and deleting are not
there yet; use the routes at `/docs` on the box (section *backup*):

| Route | What it does |
| --- | --- |
| `POST /api/v1/backup/check` | tries the login and creates the folder |
| `POST /api/v1/backup/run` | backs up now |
| `GET /api/v1/backup/backups` | lists the backups on the server |
| `GET /api/v1/backup/status` | when the last backup was made, and what went wrong |
| `POST /api/v1/backup/restore` | restores a backup (`{"name": "...", "config": true}`) |
| `DELETE /api/v1/backup/backups/<name>` | deletes a backup from the server |

`POST /api/v1/backup/run` can also be put on a card (action `backup.backup_now`). Restoring cannot.

## Restoring

Restoring overwrites the settings, cards and playlists with the ones in the backup. The current ones are saved first in
`backups/pre-restore-*.tar.gz` in the Lauschkiste home (the last three are kept). Restart Lauschkiste afterwards.

Restoring onto a box with different hardware (another sound card or reader)? Send `"config": false`: the main
configuration (`lauschkiste.yaml`) stays as it is, and cards and playlists are restored.
