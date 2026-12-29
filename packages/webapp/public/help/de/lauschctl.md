# Befehle auf der Box

Einige Einstellungen ändern das Betriebssystem und brauchen Administratorrechte. Die erledigt `lauschctl` direkt auf der Box. Dazu meldest du dich per SSH an, z. B. am Computer im Terminal:

```bash
ssh <benutzer>@<name-oder-ip-der-box>
```

Jeder Einrichtungsschritt prüft zuerst und ändert nur, was fehlt; erneutes Ausführen schadet nicht. `lauschctl setup --list` zeigt alle Schritte, `lauschctl setup --check` nur, was fehlt.

## Übersicht

| Befehl | Wofür |
| --- | --- |
| `lauschctl setup` | alles einrichten (fragt nach) |
| `lauschctl setup <schritt>` | einen Schritt, z. B. `samba` |
| `lauschctl update` | auf die neueste Version aktualisieren |
| `lauschctl plugin list` | installierte Plugins |
| `lauschctl uninstall` | Lauschkiste von der Box entfernen (`--check` zeigt vorher, was passiert) |
| `lauschctl home` | wo Einstellungen und Bibliothek liegen |

## Samba {#samba}

```bash
lauschctl setup samba
```

Installiert Samba, gibt die Bibliothek als `lauschkiste` frei und fragt nach einem Samba-Passwort. Danach lassen sich Freigabe und Passwort in der Web-App ändern (Einstellungen → Bibliothek).

## Lesegerät {#reader}

```bash
lauschctl setup rfid
```

Fragt, welches Lesegerät angeschlossen ist (z. B. RC522, USB-Leser) und wie es verdrahtet ist, schaltet das passende Plugin ein und installiert, was es braucht. Danach Lauschkiste neu starten.

## Audio {#audio}

```bash
lauschctl setup raspi
lauschctl setup audio
```

`raspi` schreibt in die Boot-Konfiguration (`config.txt`), was in den Einstellungen des Raspberry-Pi-Geräte-Plugins und der Peripherie gewählt ist: Soundkarte (z. B. MAX98357A, HiFiBerry), eingebauter Kopfhörerausgang, I²C, SPI und der Abschalt-Pin eines Ein-/Aus-Tasters. Danach die Box neu starten. Was noch fehlt, zeigt Einstellungen → Hardware. `audio` legt fest, welche Ausgänge Lauschkiste anbietet.

## Handys über Bluetooth {#phones}

```bash
lauschctl setup bluetooth
```

Macht die Box zum Bluetooth-Lautsprecher für Handys. Danach die Box neu starten. Koppeln und auswählen, welches Handy spielen darf, geht dann in der Web-App (Einstellungen → Wiedergabe & Audio, oder das Handy-Symbol im Player).

## Update {#update}

```bash
lauschctl update
```

Holt die neueste Version, installiert sie und startet Lauschkiste neu. Einstellungen, Karten und Bibliothek bleiben erhalten.

## Kiosk {#kiosk}

```bash
lauschctl setup kiosk
```

Installiert ein minimales Grafiksystem und den Browser Chromium, meldet sich selbst an und zeigt nach dem Start die Web-App im Vollbild auf dem angeschlossenen Bildschirm. Starte die Box danach neu. Was der Bildschirm zeigt und die Bildschirmtastatur stellst du unter Einstellungen → Bildschirm ein.

## Hotspot {#hotspot}

```bash
lauschctl setup autohotspot
```

Öffnet ein eigenes WLAN, wenn kein bekanntes in Reichweite ist, z. B. unterwegs.

## Weitere Schritte

| Schritt | Wofür |
| --- | --- |
| `extra_plugins` | Plugins von PyPI, GitHub (`github:besitzer/repo@tag`) oder einer URL installieren und aktivieren |
| `device` | welche Art Maschine das ist (bestimmt, was die anderen Schritte anbieten) |
| `hardware` | die Soundkarte auf der Stiftleiste (Raspberry Pi) |
| `peripherals` | was angeschlossen ist: pHAT BEAT, Power-Taster, Batteriemonitor, Tasten und Drehregler, eigene Plugins |
| `boot` | ruhiger Start (keine Startmeldungen oder Logo, einige Erststart-Dienste aus; Bluetooth optional) |
| `kiosk` | Web-App auf einem angeschlossenen Bildschirm |
| `port` | Web-App auf Port 80, also ohne `:5556` in der Adresse (ein systemd-Socket leitet weiter) |
| `service` | Lauschkiste als Dienst beim Start |
