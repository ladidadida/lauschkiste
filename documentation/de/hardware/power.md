# Ein-Aus-Taste und Akku

> **Mit Vorsicht benutzen.** Ein-Aus-Taste und Akku sind experimentell und kaum an echter Hardware getestet. Probiere
> Ausschalten und Laden mit deinen Teilen aus, bevor du die Box zuschraubst, nimm einen Akku mit Schutzschaltung und lass
> die ersten Ladevorgänge nicht unbeaufsichtigt.

## Ein-Aus-Taste (Pimoroni OnOff SHIM)

Das OnOff SHIM schaltet den Pi mit einem Tastendruck ein, fährt ihn mit dem nächsten sauber herunter und trennt dann den
Strom. In Lauschkiste ist es das Plugin *Ein-Aus-Taste* mit der Vorgabe *Pimoroni OnOff SHIM* (Taste an GPIO17,
Abschalten über GPIO4). Ein Pimoroni-Skript ist nicht nötig.

1. Antworte in `lauschctl setup` auf „Is a power button attached“ mit *ja* (oder schalte das Plugin unter
   Einstellungen → Plugins ein und starte neu).
2. `lauschctl setup raspi`, dann Neustart. Das fügt `dtoverlay=gpio-poweroff,gpiopin=4,active_low=1` zur
   Startkonfiguration hinzu, was den Strom trennt, sobald das System angehalten ist.

Ein Druck fährt Lauschkiste herunter wie eine Ausschalt-Karte: Die Wiedergabe stoppt, die Positionen werden gespeichert, der
Abschaltton spielt, dann hält der Pi an und das SHIM schaltet ihn aus. Andere Ein-Aus-Taster funktionieren genauso mit der
Hardware *Eigene Pins*.

### Externes Abschaltsignal

Mit der Hardware *Externes Signal* horcht das Plugin nur auf einen Pin (Standard GPIO4), den ein Soft-Taster oder eine
Stromverwaltungs-Platine ansteuert; einen Abschalt-Pin gibt es nicht. War das Signal so lange aktiv wie *Drücken für*
(Standard 1,5 s) und wird dann wieder inaktiv, fährt die Box herunter; kürzere Signale werden ignoriert. Ein Signal, das
beim Start schon aktiv ist (der Druck, der die Box eingeschaltet hat), wird ignoriert: Das Horchen beginnt, sobald der
Pin inaktiv war und die *Beruhigungszeit* (Standard 2 s) vergangen ist. Weitere Einstellungen: *Aktiver Pegel* (Standard
niedrig), *Pull-Widerstand* (Standard keiner; Pull-up braucht aktiv niedrig, Pull-down aktiv hoch) und *Entprellen*
(Standard 0,05 s).

### Das SHIM getrennt verdrahten

Das SHIM hat einen 12-poligen Header, der gelötet werden muss. Um Pins für anderes zu sparen, kannst du es getrennt
verdrahten:

| Name auf der Platine | Pin der Platine | Pin am Raspberry Pi | Name |
| --- | --- | --- | --- |
| 3.3V | 1 | 1, 17 | 3V3 |
| 5V | 2 | 2 | 5V |
| 5V | 4 | 4 | 5V |
| GND | 6 | 6, 9, 20, 25 | Masse |
| GPLCLK0 | 7 | 7 | GPIO4 |
| GPIO17 | 11 | 11 | GPIO17 |

Mehr unter [pinout.xyz](https://pinout.xyz/pinout/onoff_shim).

## Akkuüberwachung

Das Plugin *Akku* liest einen Akkusensor an I²C, zeigt den Ladestand unter Einstellungen → Status, führt eine Aktion aus, wenn
der Akku schwach wird (zum Beispiel einen Warnton), und fährt die Box sauber herunter, bevor er leer ist. Beantworte die Frage
nach einer Akkuüberwachung in `lauschctl setup`; der Pi schaltet I²C ein (`lauschctl setup raspi`, dann Neustart).

| Treiber | Sensor | Ladestand aus |
| --- | --- | --- |
| `max17048` | MAX17048-Ladestandsmesser (Adafruit-, SparkFun-LiPo-Platinen), Adresse 0x36 | dem Messer |
| `ina219` | INA219-Strom- und Spannungssensor | der Spannung (`empty_voltage` bis `full_voltage`) |
| `bq25895` | BQ25895-Laderegler, Adresse 0x6A: stellt auch ein, wie der Akku geladen wird, und zeigt den Ladezustand | der Spannung (`empty_voltage` bis `full_voltage`); 100 %, wenn der Regler „voll“ meldet |
| `simulator` | keiner, entlädt sich langsam | der Spannung |

```yaml
plugins:
  battery:
    driver: max17048
    i2c_bus: 1                 # SDA ist GPIO2, SCL GPIO3
    warning_voltage: 3300      # Millivolt: führt warning_action einmal aus
    shutdown_voltage: 3000     # Millivolt: fährt die Box herunter
    warning_action: {action: jingle.play, args: {sound: /pfad/zu/akku-schwach.wav}}
```

### Laderegler BQ25895

Mit dem Treiber `bq25895` richtet Lauschkiste den Laderegler ein und zeigt, was er tut. Unter Einstellungen → Status siehst du
Ladestand und Spannung, den Zustand (entlädt, lädt, voll, oder lädt nicht, obwohl externe Stromversorgung angeschlossen ist),
ob externe Stromversorgung angeschlossen ist, den Ladestrom, die Spannung am Stromeingang und an der Systemschiene (damit wird der Raspberry Pi versorgt) und Fehler des Reglers (Problem mit dem Netzteil, zu heiß oder zu kalt,
Sicherheits-Timer abgelaufen, ...). Auf der Player-Seite und in der Kiosk-App erscheint ein kleines Akku-Symbol. Der Ladestand ist eine
Schätzung aus der Spannung. Der BQ25895 kann den Strom aus dem Akku nicht messen; der Treiber `ina219` zeigt ihn als
Entladestrom. Solange externe Stromversorgung angeschlossen ist, gibt es keine Warnung bei niedrigem Akkustand
und kein Herunterfahren.

| Einstellung | Bedeutung | Standard | Erlaubt |
| --- | --- | --- | --- |
| `charge_current_ma` | Ladestrom | 512 | 64 bis 2048, in Schritten von 64 |
| `charge_voltage_mv` | Ladespannung | 4192 | 3840 bis 4400, in Schritten von 16 |
| `precharge_current_ma` | Strom, solange der Akku tiefentladen ist | 128 | 64 bis 1024, in Schritten von 64 |
| `termination_current_ma` | Unter diesem Strom endet das Laden | 128 | 64 bis 1024, in Schritten von 64 |
| `input_current_limit_ma` | Grenze des Netzteils (leer: automatisch, aus der Erkennung des Netzteils) | automatisch | 100 bis 3250, in Schritten von 50 |
| `min_system_voltage_mv` | Mindest-Systemspannung | 3500 | 3000 bis 3700, in Schritten von 100 |
| `temperature_limit_c` | Über dieser Temperatur des Reglers verringert er den Strom | 80 | 60, 80, 100, 120 |
| `safety_timer_h` | Nach dieser Zeit endet das Laden | 12 | 5, 8, 12, 20 |

**Brandgefahr:** Eine normale LiPo- oder Li-Ion-Zelle darf nicht über 4,2 V geladen werden. Stelle `charge_voltage_mv` nur
dann über 4200, wenn das Datenblatt der Zellen es erlaubt. Lauschkiste schreibt dann eine Warnung ins Log.

Werte außerhalb der Grenzen werden abgelehnt. Hat der Regler seine Einstellungen verloren (nach einem Reset), werden sie wieder
geschrieben; das wird bei jeder Messung geprüft. Fest und nicht einstellbar: der Watchdog des Reglers ist aus, es gibt keine
Hochvolt-Verhandlung mit dem Netzteil (HVDCP, MaxCharge), der Boost-Ausgang ist aus und der Sicherheits-Timer lässt sich nicht
abschalten.

```yaml
plugins:
  battery:
    driver: bq25895
    charge_current_ma: 1024
    input_current_limit_ma: 2000   # weglassen für automatisch
```

**Prüfe vor der Benutzung die Hardware:**

- Der Regler erkennt USB-Strom (die Leitungen D+/D- des Anschlusses sind mit dem Regler verbunden).
- Das Netzteil kann nicht auf mehr als 5 V verhandelt werden, bevor die Software läuft (kein Schnelllade-Netzteil, das auf 9 V oder 12 V schaltet).
- Der Akku verträgt die Standardwerte des Reglers, die gelten, bis Lauschkiste startet (2048 mA Ladestrom, 4,352 V).
- Temperaturmessung (NTC) und Polung des Akku-Anschlusses stimmen.
