# Power button and battery

> **Use with caution.** The power button and the battery are experimental and hardly tested on real hardware. Test
> switching off and charging with your parts before you close the box, use a battery with a protection circuit, and do not
> leave the first charges unattended.

## Power button (Pimoroni OnOff SHIM)

The OnOff SHIM switches the Pi on with a button press, shuts it down cleanly with the next press and then cuts the
power. In Lauschkiste it is the plugin *Power button* with the preset *Pimoroni OnOff SHIM* (button on GPIO17, power
off on GPIO4). No Pimoroni script is needed.

1. Answer *yes* to "Is a power button attached" in `lauschctl setup` (or switch on the plugin under Settings → Plugins
   and restart).
2. `lauschctl setup raspi`, then restart. This adds `dtoverlay=gpio-poweroff,gpiopin=4,active_low=1` to the boot
   configuration, which cuts the power once the system has halted.

A press shuts Lauschkiste down like a shutdown card: playback stops, positions are saved, the shutdown sound plays, then
the Pi halts and the SHIM switches it off. Other power buttons work the same way with the hardware *Own pins*.

### External shutdown signal

With the hardware *External signal* the plugin only listens to one pin (default GPIO4) that a soft button or a power
management board drives; it has no power-off pin. When the signal was active for *Press for* (default 1.5 s) and then
goes inactive again, the box shuts down; shorter signals are ignored. A signal that is already active at start-up (the
press that powered the box on) is ignored: listening starts once the pin was inactive and the *Settle time* (default
2 s) has passed. Further settings: *Active level* (default low), *Pull resistor* (default none; a pull-up needs active
low, a pull-down active high) and *Debounce* (default 0.05 s).

### Wiring the SHIM separately

The SHIM has a 12-pin header that needs soldering. To save pins for other things you can wire it separately:

| Board pin name | Board pin | Raspberry Pi pin | Name |
| --- | --- | --- | --- |
| 3.3V | 1 | 1, 17 | 3V3 |
| 5V | 2 | 2 | 5V |
| 5V | 4 | 4 | 5V |
| GND | 6 | 6, 9, 20, 25 | ground |
| GPLCLK0 | 7 | 7 | GPIO4 |
| GPIO17 | 11 | 11 | GPIO17 |

More at [pinout.xyz](https://pinout.xyz/pinout/onoff_shim).

## Battery monitor

The plugin *Battery* reads a battery sensor on I²C, shows the charge under Settings → Status, runs an action when the
battery gets low (for example a warning sound) and shuts the box down cleanly before it is empty. Answer the question
about a battery monitor in `lauschctl setup`; the Pi device plugin switches I²C on (`lauschctl setup raspi`, then restart).

| Driver | Sensor | Charge from |
| --- | --- | --- |
| `max17048` | MAX17048 fuel gauge (Adafruit, SparkFun LiPo boards), address 0x36 | the gauge |
| `ina219` | INA219 current and voltage sensor | the voltage (`empty_voltage` to `full_voltage`) |
| `bq25895` | BQ25895 battery charger, address 0x6A: also sets how the battery is charged and shows the charging state | the voltage (`empty_voltage` to `full_voltage`); 100 % when the charger reports *full* |
| `simulator` | none, discharges slowly | the voltage |

```yaml
plugins:
  battery:
    driver: max17048
    i2c_bus: 1                 # SDA is GPIO2, SCL GPIO3
    warning_voltage: 3300      # millivolts: runs warning_action once
    shutdown_voltage: 3000     # millivolts: shuts the box down
    warning_action: {action: jingle.play, args: {sound: /path/to/low-battery.wav}}
```

### Charger BQ25895

With the driver `bq25895` Lauschkiste configures the charger and shows what it does. Under Settings → Status you see the
charge level and voltage, the state (discharging, charging, full, or not charging while external power is connected), whether
external power is connected, the charge current, the voltage at the power input and of the system rail (what the
Raspberry Pi is supplied with) and faults of the charger (problem with the power supply, too hot or too
cold, safety timer expired, ...). The player page and the kiosk app show a small battery symbol. The charge level is an
estimate from the voltage. The BQ25895 cannot measure the current drawn from the battery; the driver `ina219` shows it
as discharge current. While external power is connected there is no low-battery warning and no shutdown.

| Setting | Meaning | Default | Allowed |
| --- | --- | --- | --- |
| `charge_current_ma` | Charge current | 512 | 64 to 2048, steps of 64 |
| `charge_voltage_mv` | Charge voltage | 4192 | 3840 to 4400, steps of 16 |
| `precharge_current_ma` | Current while the battery is deeply discharged | 128 | 64 to 1024, steps of 64 |
| `termination_current_ma` | Charging ends below this current | 128 | 64 to 1024, steps of 64 |
| `input_current_limit_ma` | Limit of the power supply (empty: automatic, from the detection of the power supply) | automatic | 100 to 3250, steps of 50 |
| `min_system_voltage_mv` | Minimum system voltage | 3500 | 3000 to 3700, steps of 100 |
| `temperature_limit_c` | Above this temperature of the charger it reduces the current | 80 | 60, 80, 100, 120 |
| `safety_timer_h` | Charging stops after this time | 12 | 5, 8, 12, 20 |

**Fire hazard:** a normal LiPo or Li-ion cell must not be charged above 4.2 V. Set `charge_voltage_mv` above 4200 only for
cells whose data sheet allows it. Lauschkiste then writes a warning to the log.

Values outside the limits are rejected. The settings are written again when the charger has lost them (after a reset); this
is checked with every reading. Fixed and not configurable: the watchdog of the charger is off, there is no high-voltage
negotiation with the power supply (HVDCP, MaxCharge), the boost output is off and the safety timer cannot be switched off.

```yaml
plugins:
  battery:
    driver: bq25895
    charge_current_ma: 1024
    input_current_limit_ma: 2000   # leave out for automatic
```

**Check the hardware before you use it:**

- The charger detects USB power (the D+/D- lines of the connector reach the charger).
- The power supply cannot be negotiated above 5 V before the software runs (no fast-charge adapter that switches to 9 V or 12 V).
- The battery pack tolerates the defaults of the charger, which apply until Lauschkiste starts (2048 mA charge current, 4.352 V).
- Temperature sensing (NTC) and the polarity of the battery connector are correct.
