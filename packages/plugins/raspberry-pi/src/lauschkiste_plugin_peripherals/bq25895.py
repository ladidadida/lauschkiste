"""Driver for the TI BQ25895 battery charger (I²C address 0x6A).

The driver configures how the battery is charged and reads its state. Fixed, not configurable:
the charger watchdog is off, there is no high-voltage negotiation with the power supply (HVDCP and
MaxCharge off), the boost output is off and the safety timer cannot be disabled.

The registers lose their values when the charger resets (power-on reset, watchdog), so the monitor
calls ``ensure_configured`` with every reading and the driver writes the settings again if the
bits it manages differ.
"""

import logging
import time
from dataclasses import dataclass, field
from typing import Any, Callable, List, Optional

logger = logging.getLogger('lauschkiste.battery.bq25895')

ADDRESS = 0x6A
#: Tries per bus access, and the pause between them (seconds)
BUS_ATTEMPTS = 4
BUS_RETRY_PAUSE = 0.02

REG_IINLIM = 0x00
REG_ADC = 0x02
REG_CONFIG = 0x03
REG_ICHG = 0x04
REG_PRECHG_TERM = 0x05
REG_VREG = 0x06
REG_TIMER = 0x07
REG_THERMAL = 0x08
REG_STATUS = 0x0B
REG_FAULT = 0x0C
REG_BATV = 0x0E
REG_SYSV = 0x0F
REG_VBUS = 0x11
REG_ICHGR = 0x12
REG_ID = 0x14

#: Part number of the BQ25895 in REG14[5:3]
PART_NUMBER = 0b111

#: A normal LiPo/Li-ion cell must not be charged above this
NORMAL_CELL_MV = 4200

CHARGE_CURRENT_STEP = 64
CHARGE_CURRENT_MAX = 3008
PRECHARGE_STEP = 64
PRECHARGE_RANGE = (64, 1024)
TERMINATION_RANGE = (64, 1024)
VREG_BASE, VREG_STEP, VREG_MAX_CODE = 3840, 16, 0b111111
IINLIM_BASE, IINLIM_STEP, IINLIM_RANGE = 100, 50, (100, 3250)
SYS_MIN_BASE, SYS_MIN_STEP, SYS_MIN_RANGE = 3000, 100, (3000, 3700)
THERMAL_LIMITS = (60, 80, 100, 120)
SAFETY_TIMERS = (5, 8, 12, 20)

#: The bits of every register that the driver manages (it never touches the others)
MANAGED = {
    REG_ADC: 0b01011101,       # CONV_RATE=1, ICO_EN, HVDCP_EN=0, MAXC_EN=0, AUTO_DPDM_EN
    REG_CONFIG: 0b00111110,    # OTG_CONFIG=0, CHG_CONFIG=1, SYS_MIN
    REG_ICHG: 0b01111111,
    REG_PRECHG_TERM: 0xFF,
    REG_VREG: 0b11111100,
    REG_TIMER: 0b10111110,     # EN_TERM, WATCHDOG=00, EN_TIMER=1, CHG_TIMER
    REG_THERMAL: 0b00000011,   # TREG
}


def _clamp(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))


@dataclass(frozen=True)
class ChargerSettings:
    """What the charger is told; every value is rounded down to a step of its register."""

    charge_current_ma: int = 512
    charge_voltage_mv: int = 4192
    precharge_current_ma: int = 128
    termination_current_ma: int = 128
    input_current_limit_ma: Optional[int] = None  # None: automatic, from the detection of the power supply
    min_system_voltage_mv: int = 3500
    temperature_limit_c: int = 80
    safety_timer_h: int = 12

    @classmethod
    def from_config(cls, config) -> 'ChargerSettings':
        defaults = cls()
        values = {name: config.get(name, getattr(defaults, name)) for name in cls.__dataclass_fields__}
        if values['input_current_limit_ma'] in (None, 0):
            values['input_current_limit_ma'] = None
        return cls(**values)

    def registers(self) -> dict:
        """Register -> (mask, value) for everything the driver manages."""
        limit = self.input_current_limit_ma
        auto = limit is None
        # Continuous conversion always; automatic limit: detection of the power supply and current optimiser on,
        # otherwise the limit is the written one. HVDCP and MaxCharge (high-voltage negotiation) are always off.
        adc = 0b01000000 | ((0b00010000 | 0b00000001) if auto else 0)
        result = {
            REG_ADC: (MANAGED[REG_ADC], adc),
            REG_CONFIG: (MANAGED[REG_CONFIG],
                         0b00010000 | (_clamp((self.min_system_voltage_mv - SYS_MIN_BASE) // SYS_MIN_STEP, 0, 7) << 1)),
            REG_ICHG: (MANAGED[REG_ICHG], _clamp(self.charge_current_ma // CHARGE_CURRENT_STEP, 0,
                                                 CHARGE_CURRENT_MAX // CHARGE_CURRENT_STEP)),
            REG_PRECHG_TERM: (MANAGED[REG_PRECHG_TERM],
                              (_clamp(self.precharge_current_ma // PRECHARGE_STEP - 1, 0, 15) << 4)
                              | _clamp(self.termination_current_ma // PRECHARGE_STEP - 1, 0, 15)),
            REG_VREG: (MANAGED[REG_VREG],
                       _clamp((self.charge_voltage_mv - VREG_BASE) // VREG_STEP, 0, VREG_MAX_CODE) << 2),
            REG_TIMER: (MANAGED[REG_TIMER],
                        0b10000000 | 0b00001000 | (SAFETY_TIMERS.index(self.safety_timer_h) << 1)),
            REG_THERMAL: (MANAGED[REG_THERMAL], THERMAL_LIMITS.index(self.temperature_limit_c)),
        }
        if limit is not None:
            result[REG_IINLIM] = (0b00111111, _clamp((limit - IINLIM_BASE) // IINLIM_STEP, 0, 63))
        return result


@dataclass
class ChargerStatus:
    voltage_mv: int
    charging_state: str                 # discharging, charging, full or not_charging
    external_power: bool
    charge_current_ma: int
    faults: List[str] = field(default_factory=list)
    vbus_mv: int = 0                    # voltage at the power input; 0 without external power
    system_mv: int = 0                  # voltage of the system rail (what the Raspberry Pi is supplied with)


NTC_FAULTS = {0b010: 'ntc_cold', 0b011: 'ntc_hot', 0b101: 'ntc_cold', 0b110: 'ntc_hot'}
CHARGE_FAULTS = {1: 'input', 2: 'thermal_shutdown', 3: 'safety_timer'}


def decode_faults(register: int) -> List[str]:
    """Names of the faults in the fault register."""
    faults = []
    if register & 0x80:
        faults.append('watchdog')
    if register & 0x40:
        faults.append('boost')
    charge = (register >> 4) & 0b11
    if charge:
        faults.append(CHARGE_FAULTS[charge])
    if register & 0x08:
        faults.append('battery_overvoltage')
    ntc = register & 0b111
    if ntc:
        faults.append(NTC_FAULTS.get(ntc, 'ntc'))
    return faults


class Bq25895Reader:
    """Configures the charger and reads the battery voltage and the charging state."""

    def __init__(self, settings: ChargerSettings, bus: int = 1, address: int = ADDRESS, smbus: Any = None):
        if smbus is None:
            from smbus2 import SMBus
            smbus = SMBus(bus)
        self._bus = smbus
        self._address = address
        self._settings = settings
        self._status: Optional[ChargerStatus] = None
        part = (self._read(REG_ID) >> 3) & 0b111
        if part != PART_NUMBER:
            raise RuntimeError(f"No BQ25895 at address {address:#04x} on I²C bus {bus} (part number {part:#05b})")
        if settings.charge_voltage_mv > NORMAL_CELL_MV:
            logger.warning(f"Charge voltage {settings.charge_voltage_mv} mV: a normal LiPo/Li-ion cell can catch fire above "
                           f"{NORMAL_CELL_MV} mV. Only use it with cells made for it.")
        self.apply()

    def _retry(self, call: Callable[[], Any]) -> Any:
        """Runs a bus access again after a short pause when it fails: the Raspberry Pi's I²C bus drops
        the odd transfer (NACK, Errno 5 or 121), which says nothing about the charger."""
        for attempt in range(BUS_ATTEMPTS):
            try:
                return call()
            except OSError:
                if attempt == BUS_ATTEMPTS - 1:
                    raise
                time.sleep(BUS_RETRY_PAUSE)

    def _read(self, register: int) -> int:
        return self._retry(lambda: self._bus.read_byte_data(self._address, register))

    def _write(self, register: int, value: int) -> None:
        self._retry(lambda: self._bus.write_byte_data(self._address, register, value))

    def _update(self, register: int, mask: int, value: int) -> bool:
        """Sets the masked bits; True if they had to be changed."""
        current = self._read(register)
        wanted = (current & ~mask & 0xFF) | (value & mask)
        if wanted == current:
            return False
        self._write(register, wanted)
        return True

    def apply(self) -> bool:
        """Writes the settings; True if any register differed (a reset charger, or the first call)."""
        changed = False
        for register, (mask, value) in self._settings.registers().items():
            changed |= self._update(register, mask, value)
        if changed:
            logger.info("Charger configured: " + ', '.join(f"{name}={value}" for name, value in
                                                          vars(self._settings).items()))
        return changed

    def ensure_configured(self) -> None:
        """Writes the settings again if the charger lost them (after a reset)."""
        if self.apply():
            logger.warning("The charger had lost its configuration (reset): written again")

    def read(self) -> ChargerStatus:
        self.ensure_configured()
        status = self._read(REG_STATUS)
        charge = (status >> 3) & 0b11
        external = bool(self._read(REG_VBUS) & 0x80) and (status >> 5) & 0b111 not in (0, 7)
        self._read(REG_FAULT)  # the register latches: the first read returns the faults since the last read
        faults = decode_faults(self._read(REG_FAULT))
        if charge in (1, 2):
            state = 'charging'
        elif charge == 3:
            state = 'full'
        else:
            state = 'not_charging' if external else 'discharging'
        current = (self._read(REG_ICHGR) & 0x7F) * 50
        voltage = 2304 + (self._read(REG_BATV) & 0x7F) * 20
        vbus_register = self._read(REG_VBUS)
        vbus = 2600 + (vbus_register & 0x7F) * 100 if vbus_register & 0x80 else 0
        system = 2304 + (self._read(REG_SYSV) & 0x7F) * 20
        self._status = ChargerStatus(voltage, state, external, current if state == 'charging' else 0, faults,
                                     vbus, system)
        return self._status

    def voltage_mv(self) -> int:
        return self.read().voltage_mv

    def status(self) -> Optional[ChargerStatus]:
        return self._status
