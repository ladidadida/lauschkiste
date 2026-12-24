# Unterwegs: die Box öffnet ihr eigenes WLAN

Auf einer Reise, bei der Oma oder im Auto gibt es kein WLAN, das die Box kennt. Mit dem *Hotspot* öffnet die Box dann ein
eigenes WLAN. Du verbindest dein Handy damit und öffnest die Webseite wie gewohnt.

> [!IMPORTANT]
> Der Hotspot ändert, wie die Box das Netzwerk benutzt. Geht etwas schief, verlierst du die Verbindung zur Box und musst die
> SD-Karte in einen Computer stecken, um es zu reparieren. Stell erst sicher, dass sich die Box mit deinem Heim-WLAN
> verbindet, und schalte den Hotspot nicht ein, solange du die Box nur über WLAN erreichst und keinen zweiten Zugang hast
> (Bildschirm und Tastatur oder ein Kabel).

## Einschalten

```bash
lauschctl setup autohotspot
```

Der Schritt braucht ein Raspberry Pi OS mit NetworkManager (die Versionen Bookworm und Trixie). Er fragt nach einem Namen,
einem Passwort und einer Adresse für den Hotspot. Vorgaben:

| | Vorgabe |
| --- | --- |
| Name (SSID) | `Lauschkiste_<Name der Box>` |
| Passwort | `PlayItLoud!` (ändere es) |
| Adresse der Box | `10.0.0.1` |

## Benutzen

Findet die Box kein bekanntes WLAN (auch nach einem Neustart), öffnet sie nach kurzer Zeit den Hotspot. Verbinde dein Handy
mit dem Passwort und öffne `http://10.0.0.1`. Zu Hause verbindet sich die Box wieder von selbst mit deinem WLAN.

## Ein neues WLAN hinzufügen

Öffne in der Web-App *Einstellungen → System → WLAN* (schalte vorher unter *Plugins* das Plugin *WLAN* ein). Die Seite
zeigt die Verbindung und den Hotspot, listet die gespeicherten Netze auf und lässt dich ein Netz suchen, sein Passwort
eingeben und dich damit verbinden.
Du kannst auch den Namen und das Passwort eines Netzes eingeben, das gerade außer Reichweite ist, und es für später
speichern. Die Box verbindet sich automatisch, sobald es verfügbar ist.

Das geht auch, während du auf dem Hotspot bist. Die Box hat nur ein WLAN-Funkmodul und schließt deshalb den Hotspot, um
sich mit dem neuen Netz zu verbinden; dein Handy verliert kurz die Verbindung. Klappt es, verbinde dein Handy mit deinem
eigenen WLAN und öffne `http://<Name der Box>.local`. Klappt es nicht (falsches Passwort, außer Reichweite), öffnet die
Box nach etwa einer Minute den Hotspot wieder; verbinde dich damit, und die WLAN-Seite nennt den Grund. Solange der
Hotspot offen ist, kann die Box keine Netze suchen: Tippe den Netznamen ein.

Ohne die Web-App meldest du dich per SSH an der Box an (`ssh <Benutzer>@10.0.0.1`) und nutzt `sudo raspi-config`
(*Systemoptionen → Wireless LAN*) oder `nmtui`.

## Ausschalten

```bash
sudo systemctl disable --now autohotspot.timer
```

Ohne ihn ist die Box nicht mehr erreichbar, wenn kein bekanntes WLAN in der Nähe ist.

## Wenn es nicht funktioniert

```bash
sudo systemctl status autohotspot.service
sudo journalctl -u autohotspot.service -n 50
```

Verbindet sich die Box nicht mit deinem Heim-WLAN, fällt sie auf den Hotspot zurück, damit du noch einen Zugang hast.
Prüfe dann die WLAN-Einstellungen.
