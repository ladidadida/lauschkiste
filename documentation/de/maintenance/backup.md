# Sicherung auf einer Nextcloud

Das Plugin *Backup* kopiert Einstellungen, Karten und Playlists der Box auf deine Nextcloud (oder einen anderen
WebDAV-Server), von Hand oder nach Zeitplan. Wenn die SD-Karte ausfällt, bekommt eine neue Box von dort alles zurück.

## Was gesichert wird

- die Einstellungen (`settings/*.yaml` und `*.json`: Konfiguration, Karten, Podcast-Abos, Radiosender, Positionen)
- die Playlists

Nicht dabei: die Musik und Hörbücher selbst, der Bibliotheksindex und der Cache (die baut die Box neu auf) und
`secrets.yaml` mit Passwörtern und API-Schlüsseln. Nach einer Wiederherstellung auf einer neuen Box gibst du diese in den
Einstellungen neu ein.

## Einrichten

1. In der Nextcloud ein App-Passwort anlegen: *Einstellungen, Sicherheit, Geräte & Sitzungen*, Name "Lauschkiste". Mit
   Zwei-Faktor-Anmeldung ist das nötig; ohne ist es trotzdem sicherer als dein echtes Passwort.
2. Plugin einschalten: `lauschctl plugin enable backup`, dann Lauschkiste neu starten.
3. In der Webapp unter *Einstellungen*, *Sicherung (Nextcloud)*: Nextcloud-Adresse (`https://cloud.example.org`),
   Benutzername, App-Passwort und einen Ordner eintragen (Vorgabe `Lauschkiste`; wird angelegt, falls er fehlt).
4. *Automatisch sichern* auf täglich oder wöchentlich stellen. *Aufzubewahrende Sicherungen* legt fest, wie viele
   Sicherungen dieser Box auf dem Server bleiben.

Anderer WebDAV-Server (ownCloud, Synology, ...): die volle Adresse eines WebDAV-Ordners bei *WebDAV-Adresse* eintragen.

## Benutzen

In der Webapp hat die Seite *Sicherung (Nextcloud)* in den Einstellungen die Knöpfe *Verbindung testen* (probiert die
Anmeldung und legt den Ordner an) und *Jetzt sichern* und listet die Sicherungen auf dem Server. Speichere vorher die
Einstellungen. Wiederherstellen und Löschen gibt es dort noch nicht; nimm die Routen unter `/docs` auf der Box (Abschnitt
*backup*):

| Route | Was sie tut |
| --- | --- |
| `POST /api/v1/backup/check` | probiert die Anmeldung und legt den Ordner an |
| `POST /api/v1/backup/run` | sichert jetzt |
| `GET /api/v1/backup/backups` | listet die Sicherungen auf dem Server |
| `GET /api/v1/backup/status` | wann zuletzt gesichert wurde und was schiefging |
| `POST /api/v1/backup/restore` | stellt eine Sicherung wieder her (`{"name": "...", "config": true}`) |
| `DELETE /api/v1/backup/backups/<name>` | löscht eine Sicherung vom Server |

`POST /api/v1/backup/run` lässt sich auch auf eine Karte legen (Aktion `backup.backup_now`). Das Wiederherstellen nicht.

## Wiederherstellen

Beim Wiederherstellen werden Einstellungen, Karten und Playlists durch die der Sicherung ersetzt. Die bisherigen werden
vorher in `backups/pre-restore-*.tar.gz` im Lauschkiste-Home abgelegt (die letzten drei bleiben). Danach Lauschkiste neu
starten.

Wiederherstellen auf einer Box mit anderer Hardware (andere Soundkarte oder anderer Leser)? Dann `"config": false`
schicken: die Hauptkonfiguration (`lauschkiste.yaml`) bleibt, Karten und Playlists kommen zurück.
