# Was läuft wo?

Das meiste an Lauschkiste läuft auf jedem unterstützten Computer. Manche Funktionen brauchen bestimmte Hardware oder ein
bestimmtes System; die stehen auf dieser Seite.

## Unterstützte Systeme

| Computer | System |
| --- | --- |
| Raspberry Pi | Raspberry Pi OS Lite 12 (Bookworm) oder 13 (Trixie) |
| PC, Laptop oder Mini-PC (x86, 64 Bit) | Debian ab 12, Ubuntu ab 24.04, Linux Mint ab 22 |
| ein anderes Linux | möglich mit Python ab 3.11, aber die Systempakete installierst du selbst, und `lauschctl setup` lässt Schritte aus, die Debian brauchen |

Windows und macOS werden nicht unterstützt.

Auf einem PC fragt `lauschctl setup`, ob du *nur ausprobierst* oder ob der Computer *eine eigene Box* ist. Beim Ausprobieren
ändert es nichts am System; die unten mit **Box** markierten Funktionen gibt es deshalb nur für eine eigene Box. Ein
Raspberry Pi gilt immer als Box.

## Läuft überall

Web-App, Bibliothek, Playlists, Hörbücher, Podcasts, Radio, Server zu Hause (Audiobookshelf, OpenSubsonic, Jellyfin),
Zeitlimits, Einschlaf-Timer, USB-Leser, USB-Tasten und Medientasten. Podcasts, Radio und Server brauchen das Netzwerk;
heruntergeladene Folgen und Hörbücher spielen auch ohne.

## Braucht etwas Bestimmtes

| Funktion | Raspberry Pi | PC | Was es braucht |
| --- | --- | --- | --- |
| [Bluetooth-Kopfhörer oder -Lautsprecher](../using/sound.md#bluetooth-kopfhörer-oder--lautsprecher) | ja | ja | einen Bluetooth-Adapter und PipeWire |
| [Ein Handy spielt über die Box](../using/sound.md#ein-handy-spielt-über-die-box) | ja | Box | einen Bluetooth-Adapter, PipeWire mit WirePlumber, einen Neustart nach dem Einrichten |
| [Bildschirm an der Box](../hardware/screen.md) | ab Pi 2, empfohlen ab Pi 3 | Box | einen angeschlossenen Bildschirm; nicht auf Pi Zero W oder Pi 1 |
| [Bildschirm ausschalten](../hardware/screen.md) | ja | ja | einen Bildschirm mit steuerbarer Hintergrundbeleuchtung, die den meisten HDMI-Bildschirmen fehlt |
| [Eigenes WLAN der Box](../using/wifi-hotspot.md) | ja | Box | WLAN und NetworkManager |
| [Netzwerkordner (Samba)](../using/music.md#dateien-auf-die-box-bringen) | ja | Box | nichts weiter, das Setup installiert es |
| Webseite ohne `:5556` (Port 80) | ja | Box | Port 80 muss frei sein |
| [RFID-Leser an den Pins](../hardware/readers.md) (RC522, PN532, RDM6300) | ja | nein | die Pins des Pi |
| [Tasten, Drehregler und LEDs an den Pins](../hardware/buttons.md), pHAT BEAT | ja | nein | die Pins des Pi |
| [Soundkarten auf der Stiftleiste](../hardware/sound-cards.md) | ja | nein | die Pins des Pi |
| [Ein-Aus-Taste und Akkuüberwachung](../hardware/power.md) | ja | nein | die Pins des Pi |

Pi Zero W, Zero 2 W, 3, 4 und 5 haben Bluetooth und WLAN eingebaut. Ein Pi 1 oder 2 braucht dafür USB-Adapter. `lauschctl
setup` fragt nur nach Handys, wenn es einen Bluetooth-Adapter findet. PipeWire installiert es auf einer Box selbst; beim
Ausprobieren muss der Computer es mitbringen, wie es aktuelle Desktops tun.

## Was wir ausprobiert haben

„Läuft“ heißt in den Tabellen: dafür gebaut. Auf echten Geräten hat das Projekt benutzt:

- **Raspberry Pi Zero W** mit Raspberry Pi OS 12 und 13, auch mit einem Handy (Android) über Bluetooth,
- **Raspberry Pi 3 B** mit Raspberry Pi OS 13.

Auf einem PC wird jede Änderung automatisch installiert und gestartet, aber Handys über Bluetooth, der Bildschirm und das
eigene WLAN der Box sind dort noch nicht ausprobiert. Für einen PC mit Bildschirm nimm Debian: Bei Ubuntu kommt der Browser
als Snap-Paket, und das ist noch nicht ausprobiert. [Sag uns](https://github.com/ladidadida/lauschkiste/issues), was bei dir
läuft.
