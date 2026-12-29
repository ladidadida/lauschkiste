# Ton und Bluetooth

Die Box spielt über den Tonausgang des Raspberry Pi: die Kopfhörerbuchse, einen USB-Lautsprecher, HDMI, eine Soundkarte
auf dem Pin-Header ([Soundkarten](../hardware/sound-cards.md)) oder Bluetooth. Der Ton läuft über PipeWire, das das
aktuelle Raspberry Pi OS mitbringt.

Lauschkiste kennt **zwei Ausgänge**: den *primären*, der nach jedem Start da sein muss (dein Lautsprecher oder deine
Soundkarte), und einen optionalen *sekundären* für Bluetooth-Kopfhörer oder einen Bluetooth-Lautsprecher. Auf der Webseite
schaltest du zwischen ihnen um.

## Kein Ton?

Prüfe auf der Box (per SSH anmelden, siehe [Installieren](../get-started/install.md#2-an-der-box-anmelden)):

```bash
wpctl status                                       # listet die Ausgänge („Sinks“), der mit Stern ist der Standard
wpctl set-default <id>                             # einen anderen zum Standard machen
alsamixer                                          # Lautstärke der Soundkarte (Esc beendet)
pw-play /usr/share/sounds/alsa/Front_Center.wav    # einen Testton abspielen
```

Spielt der Testton, aber Lauschkiste ist stumm, schau unter Einstellungen → Wiedergabe und Audio und auf die
Lautstärkegrenze. Bleibt schon der Testton stumm, liegt das Problem an der Soundkarte, nicht an Lauschkiste.

## Die Ausgänge wählen

```bash
lauschctl setup audio
```

listet die Ausgänge der Box auf und fragt, welcher primär und welcher sekundär sein soll. Ausgänge von Soundkarten heißen
nach der Karte (zum Beispiel „HiFiBerry DAC+“). Ohne diesen Schritt nimmt die Box den Standardausgang des Systems.

## Bluetooth-Kopfhörer oder -Lautsprecher

Einmal koppeln, dann das Gerät als sekundären Ausgang eintragen.

```bash
bluetoothctl
```

Versetze die Kopfhörer in den Kopplungsmodus, dann in `bluetoothctl`:

```text
scan on          warten, bis dein Gerät erscheint, und seine Adresse notieren (C4:FB:20:63:C0:FE)
scan off
pair C4:FB:20:63:C0:FE
trust C4:FB:20:63:C0:FE
connect C4:FB:20:63:C0:FE
exit
```

Meckert `bluetoothctl` wegen Berechtigungen, starte es mit `sudo`. Nach ein paar Sekunden sollte `wpctl status` das Gerät als
Ausgang listen (`bluez_output...`); teste es mit `pw-play`. Wenn nicht, schalte die Kopfhörer aus und wieder ein. Starte dann
`lauschctl setup audio` noch einmal und wähle die Kopfhörer als sekundären Ausgang.

Bluetooth ist standardmäßig an; antworte in `lauschctl setup` nicht mit *ja* auf „Also switch Bluetooth off“.

## Ein Handy spielt über die Box

Manches läuft nur in der App des Anbieters, etwa Hörbücher der Onleihe oder von Audible. Dafür kann die Box der
Bluetooth-Lautsprecher eines Handys sein. Nötig sind ein
Bluetooth-Adapter (in Pi Zero W, Zero 2 W, 3, 4 und 5 eingebaut) und Raspberry Pi OS 12 oder 13, oder ein PC, der als
eigene Box eingerichtet ist; siehe [Was läuft wo?](../get-started/what-runs-where.md). Einmal auf der Box einrichten und
sie danach neu starten:

```bash
lauschctl setup bluetooth
```

Dann in der Web-App unter Einstellungen → Wiedergabe & Audio (oder im Player über das Handy-Symbol) auf **Handy koppeln**
tippen und am Handy in den Bluetooth-Einstellungen die Box wählen. Eine PIN gibt es nicht, deshalb lässt sich die Box
nur zwei Minuten lang koppeln, und das erste neue Handy beendet das Koppeln. Die Box heißt dort wie im Netzwerk; einen
anderen Namen trägst du in den Einstellungen des Plugins ein (`device_name`).

**Welches Handy spielen darf**, stellst du an derselben Stelle ein. Es ist immer nur eines verbunden:

- **Ein bestimmtes Handy**: Nur dieses kommt auf die Box, bis du etwas anderes wählst. Ist es gerade nicht erreichbar,
  bleibt die bisherige Wahl.
- **Automatisch**: Das erste Handy, das sich verbindet, hat die Box, bis es sich trennt.
- **Aus**: kein Handy.

<img src="../../assets/screenshots/de/phone.png" alt="Handy als Quelle: die Auswahl des Handys" width="260">

Läuft auf der Box nichts, kann das Handy gleich spielen. Läuft etwas, wird es nicht unterbrochen: Ein Ton sagt, dass sich ein
Handy verbunden hat, und der Player bietet **Aufs Handy umstellen** an. Bis dahin hält die Box das Handy an. Den Ton änderst
du in den Einstellungen des Plugins (`connect_sound`, leer für keinen).

Der Player zeigt dann den Titel vom Handy, und Pause, Vor und Zurück wirken auf das Handy. Eine aufgelegte Karte hält das Handy an und spielt. Ist das Handy fünf Minuten still oder getrennt, zeigt der Player wieder,
was die Box zuletzt gespielt hat. Zeitlimits, der Einschlaf-Timer und die höchste Lautstärke gelten auch für das Handy.

Auf Karten gibt es dafür die Aktionen `phone_audio.select` (ein Handy, `auto` oder `off`) und `phone_audio.pair`.

Mit dieser Einrichtung benutzt Bluetooth nur den Codec SBC, auch für Kopfhörer: Mit mehreren wechseln manche Handys ständig
hin und her, und der Ton reißt ab.

## Tasten an Bluetooth-Kopfhörern

Die Tasten für Wiedergabe, Weiter, Zurück und Lautstärke der Kopfhörer erscheinen als Eingabegeräte. Damit die Box darauf
reagiert, setze `input.media_keys: true` in den Einstellungen (standardmäßig aus, damit eine Tastatur an einem
Desktop-Computer nicht übernommen wird). Die Tasten lösen die passenden Aktionen aus (Pause, Weiter, Lautstärke). Andere Tasten
und USB-Taster stehen unter [Tasten und Drehregler](../hardware/buttons.md).

Um von einer Karte oder einer Taste zwischen Lautsprecher und Kopfhörern umzuschalten, nimm die Aktion
`volume.toggle_output`.

## Lautstärke

- Der Regler im Player stellt die Lautstärke ein.
- `volume.soft_max_volume` (Standard 70) ist die höchste einstellbare Lautstärke, ein Schutz für die Ohren. Du änderst sie
  auf der Webseite unter Einstellungen → Wiedergabe und Audio.
- `volume.startup_volume` (Standard 40) ist die Lautstärke nach dem Start.

## Startton und Endton

Beim Einschalten und beim Ausschalten spielt die Box einen Ton. Startet sie nur neu, nach einem Update, mit *Jetzt neu
starten* oder durch einen Neustart der ganzen Box, bleibt sie still: Ein Update in der Nacht weckt also niemanden. Andere
Töne oder keinen wählst du unter Einstellungen → Wiedergabe und Audio (leer für keinen).
