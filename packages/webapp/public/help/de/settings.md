# Einstellungen

Alles, was nur Lauschkiste selbst betrifft, stellst du in der Web-App ein. Änderungen werden sofort gespeichert; manche wirken erst nach einem Neustart von Lauschkiste, dann erscheint oben „Jetzt neu starten“. Das startet nur den Lauschkiste-Dienst neu, nicht die ganze Box.

| Seite | Inhalt |
| --- | --- |
| Status | Version, IP-Adresse, Speicher, Temperatur, Akku |
| Wiedergabe & Audio | Ausgänge (Name, Gerät, Lautstärkegrenze), Lautstärke, Player, Hörbücher, Podcasts, Start- und Endton, Handys über Bluetooth, Zeitlimits, Tasten von USB-Geräten und Medientasten |
| Karten | Kartenliste, Verhalten beim erneuten Auflegen, Lesegeräte (Sperrzeit, Auflegen statt Wischen, Aktion beim Abnehmen) |
| Bibliothek | Cover, Einlesen, Netzlaufwerk (Samba) |
| Plugins | Erweiterungen an- und ausschalten und einstellen, z. B. Musik- und Hörbuchserver, Raspberry Pi, GPIO-Tasten und Drehregler, Akku, Ein-/Aus-Taster |
| Hardware | Platine, belegte Pins und Schnittstellen, Pin-Konflikte |
| Bildschirm | Bildschirmtastatur, Bildschirm ausschalten, der Kiosk (eine reduzierte Ansicht für den Bildschirm an der Box) und sein Aussehen |
| System | Neustart, Herunterfahren, Sprache, Ansagen |

## Plugins

Plugins erweitern Lauschkiste um Hardware und Quellen. Ein- und Ausschalten wirkt nach einem Neustart. Fehlen einem Plugin Pakete, installiert „Installieren“ auf der Plugin-Seite sie nach; das kann einige Minuten dauern.

## Was nur auf der Box geht

Einstellungen am Betriebssystem brauchen Administratorrechte und laufen über `lauschctl setup` auf der Box: Soundkarte, I²C/SPI und Abschalt-Pin in die Boot-Konfiguration schreiben (`lauschctl setup raspi`), Samba installieren, Handys über Bluetooth, WLAN-Hotspot, Boot-Optimierung, Kiosk-Modus, Lesegerät einrichten. Siehe [Befehle auf der Box](/help/lauschctl).
