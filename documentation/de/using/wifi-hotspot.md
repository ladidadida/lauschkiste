# Unterwegs: die Box öffnet ihr eigenes WLAN

Auf einer Reise, bei der Oma oder im Auto gibt es kein WLAN, das die Box kennt. Mit dem *Hotspot* öffnet die Box dann ein
eigenes WLAN. Du verbindest dein Handy damit und öffnest die Webseite wie gewohnt.

> [!IMPORTANT]
> Solange ihr Hotspot offen ist, erreichst du die Box nur dort. Stell erst sicher, dass sich die Box mit deinem Heim-WLAN
> verbindet, und halte für den ersten Versuch einen zweiten Zugang bereit (Bildschirm und Tastatur oder ein Kabel).

## Einschalten

```bash
lauschctl setup autohotspot
```

Der Schritt braucht NetworkManager (bei Raspberry Pi OS Bookworm und Trixie dabei) und einen WLAN-Adapter, der ein eigenes
Netz öffnen kann. Auf einem normalen Computer wird er angeboten, wenn sich dort NetworkManager um das WLAN kümmert; kann
der Adapter es nicht, sagt das die Einrichtung. Er fragt nach einem Namen, einem Passwort und einer Adresse für den Hotspot. Vorgaben:

| | Vorgabe |
| --- | --- |
| Name (SSID) | `Lauschkiste_<Name der Box>` |
| Passwort | ein zufälliges, zum Beispiel `kr7m-w4tz-9hcp` |
| Adresse der Box | `10.0.0.1` |

Notiere dir das Passwort. Hast du es vergessen, rufe den Befehl noch einmal auf: Er schlägt das bisherige vor.

## Benutzen

Findet die Box kein bekanntes WLAN (auch nach einem Neustart), öffnet sie nach etwa einer Minute den Hotspot, außer es
steckt ein Netzwerkkabel. Verbinde dein Handy mit dem Passwort und öffne `http://10.0.0.1`.

Zu Hause verbindet sich die Box wieder von selbst mit deinem WLAN: Sie sucht alle drei Minuten nach bekannten Netzen, aber
nicht, solange ein Handy oder ein anderes Gerät auf dem Hotspot ist. Trenne es, wenn die Box zurück soll.

So öffnest du den Hotspot, obwohl ein bekanntes WLAN da ist, zum Beispiel zum Ausprobieren:

```bash
sudo lauschkiste-hotspot open
```

Er bleibt dann offen, bis sich die Box über die WLAN-Seite mit einem Netz verbindet, neu startet oder du ihn mit
`sudo lauschkiste-hotspot close` schließt.

## Ein neues WLAN hinzufügen

Öffne in der Web-App *Einstellungen → System → WLAN* (schalte vorher unter *Plugins* das Plugin *WLAN* ein). Die Seite
zeigt die Verbindung und den Hotspot, listet die gespeicherten Netze auf und lässt dich ein Netz suchen, sein Passwort
eingeben und dich damit verbinden.
Du kannst auch den Namen und das Passwort eines Netzes eingeben, das gerade außer Reichweite ist, und es für später
speichern. Die Box verbindet sich automatisch, sobald es verfügbar ist.

Das geht auch, während du auf dem Hotspot bist. Die Box hat nur ein WLAN-Funkmodul und schließt deshalb den Hotspot, um
sich mit dem neuen Netz zu verbinden; dein Handy verliert kurz die Verbindung. Klappt es, verbinde dein Handy mit deinem
eigenen WLAN und öffne `http://<Name der Box>.local`. Klappt es nicht (falsches Passwort, außer Reichweite), öffnet die
Box nach etwa einer Minute den Hotspot wieder; verbinde dich damit, und die WLAN-Seite nennt den Grund. Die Suche
geht auch bei offenem Hotspot; findet dein WLAN-Adapter dabei nichts, tippe den Netznamen ein.

Ohne die Web-App meldest du dich per SSH an der Box an (`ssh <Benutzer>@10.0.0.1`) und nutzt `sudo raspi-config`
(*Systemoptionen → Wireless LAN*) oder `nmtui`.

## Ausschalten

```bash
lauschctl setup autohotspot
```

Antworte auf die erste Frage mit Nein, dann wird der Hotspot entfernt. Bist du gerade über ihn verbunden, endet die
Verbindung.

Ohne ihn ist die Box nicht mehr erreichbar, wenn kein bekanntes WLAN in der Nähe ist.

## Wenn es nicht funktioniert

```bash
sudo lauschkiste-hotspot status
sudo journalctl -u lauschkiste-hotspot.service -n 50
```

Verbindet sich die Box nicht mit deinem Heim-WLAN, fällt sie auf den Hotspot zurück, damit du noch einen Zugang hast.
Prüfe dann die WLAN-Einstellungen.
