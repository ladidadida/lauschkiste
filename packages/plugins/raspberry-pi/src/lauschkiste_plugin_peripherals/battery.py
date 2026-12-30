"""The battery plugin: voltage and state of charge from a sensor, warning and shutdown levels.

Drivers: INA219 (voltage), MAX17048 (fuel gauge with its own state of charge), BQ25895 (charger:
configures the charging and reports the charging state, see ``bq25895.py``), simulator. The sensors
are on I²C; ``i2c_bus`` is the Linux bus number (``/dev/i2c-1`` on a Raspberry Pi).
"""

import logging
import threading
from typing import Any, Callable, List, Literal, Optional, Protocol

from pydantic import BaseModel, Field

from lauschkiste.framework import ActionEntry, Plugin, event, query
from lauschkiste.modules.hardware.module import Claim

from lauschkiste_plugin_peripherals import bq25895

logger = logging.getLogger('lauschkiste.battery')


class BatteryState(BaseModel):
    voltage_mv: int
    soc: int
    warning: bool
    #: Only with a charger (BQ25895): discharging, charging, full or not_charging (external power, not charging)
    charging_state: Optional[Literal['discharging', 'charging', 'full', 'not_charging']] = None
    external_power: Optional[bool] = None
    charge_current_ma: Optional[int] = None
    #: Charger: voltage at the power input (0 without external power) and of the system rail
    vbus_mv: Optional[int] = None
    system_voltage_mv: Optional[int] = None
    #: Current drawn from the battery (INA219 only; the BQ25895 cannot measure it); negative when it flows into it
    discharge_current_ma: Optional[int] = None
    #: discharging etc. aside, what the charger reports as wrong (input, thermal_shutdown, safety_timer, ntc_hot, ...)
    faults: List[str] = Field(default_factory=list)


class VoltageReader(Protocol):
    def voltage_mv(self) -> int: ...


class Ina219Reader:
    """INA219 current/voltage sensor."""

    def __init__(self, shunt_ohms: float, bus: int = 1):
        from ina219 import INA219
        self._adc = INA219(shunt_ohms, busnum=bus)
        self._adc.configure(self._adc.RANGE_16V, self._adc.GAIN_AUTO, self._adc.ADC_32SAMP, self._adc.ADC_32SAMP)

    def voltage_mv(self) -> int:
        return int(self._adc.supply_voltage() * 1000)

    def current_ma(self) -> int:
        return int(round(self._adc.current()))


class Max17048Reader:
    """MAX17048 fuel gauge: cell voltage and its own state of charge (ModelGauge)."""

    ADDRESS = 0x36
    VCELL = 0x02
    SOC = 0x04

    def __init__(self, bus: int = 1, address: int = ADDRESS, smbus=None):
        if smbus is None:
            from smbus2 import SMBus
            smbus = SMBus(bus)
        self._bus = smbus
        self._address = address

    def _word(self, register: int) -> int:
        value = self._bus.read_word_data(self._address, register)
        return ((value & 0xFF) << 8) | (value >> 8)

    def voltage_mv(self) -> int:
        return int(round(self._word(self.VCELL) * 78.125 / 1000))

    def soc(self) -> int:
        return int(max(0, min(100, round(self._word(self.SOC) / 256))))


class SimulatedReader:
    """Discharges from ``start_mv`` by ``step_mv`` per reading; for trying things out without hardware."""

    def __init__(self, start_mv: int = 4100, step_mv: int = 5):
        self._value = start_mv
        self._step = step_mv

    def voltage_mv(self) -> int:
        value = self._value
        self._value = max(0, self._value - self._step)
        return value


def state_of_charge(voltage_mv: float, empty_mv: int, full_mv: int) -> int:
    if full_mv <= empty_mv:
        return 0
    return int(max(0, min(100, round((voltage_mv - empty_mv) * 100 / (full_mv - empty_mv)))))


class BatteryMonitor:
    """Reads the voltage periodically, smooths it and reports; below the thresholds warns or shuts down."""

    def __init__(self, reader: VoltageReader, *, empty_mv: int, full_mv: int, warning_mv: int, shutdown_mv: int,
                 interval_sec: float, on_state: Callable[[BatteryState], None], on_warning: Callable[[], None],
                 on_shutdown: Callable[[], None]):
        self._reader = reader
        self._empty = empty_mv
        self._full = full_mv
        self._warning_mv = warning_mv
        self._shutdown_mv = shutdown_mv
        self._interval = interval_sec
        self._on_state = on_state
        self._on_warning = on_warning
        self._on_shutdown = on_shutdown
        self._filtered: Optional[float] = None
        self._warned = False
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self.state: Optional[BatteryState] = None

    def measure(self) -> BatteryState:
        raw = self._reader.voltage_mv()
        self._filtered = raw if self._filtered is None else 0.7 * self._filtered + 0.3 * raw
        voltage = int(round(self._filtered))
        gauge = getattr(self._reader, 'soc', None)
        soc = gauge() if callable(gauge) else state_of_charge(voltage, self._empty, self._full)
        status = self._charger_status()
        current = getattr(self._reader, 'current_ma', None)
        # On external power the voltage says nothing about the remaining charge: no warning, no shutdown
        on_power = bool(status and status.external_power)
        if status is not None and status.charging_state == 'full':
            soc = 100
        self.state = BatteryState(
            voltage_mv=voltage, soc=soc, warning=voltage < self._warning_mv and not on_power,
            **({} if status is None else {
                'charging_state': status.charging_state, 'external_power': status.external_power,
                'charge_current_ma': status.charge_current_ma, 'faults': status.faults,
                'vbus_mv': status.vbus_mv, 'system_voltage_mv': status.system_mv}),
            **({'discharge_current_ma': current()} if callable(current) else {}))
        self._on_state(self.state)
        if on_power:
            self._warned = False
        elif voltage < self._shutdown_mv:
            logger.warning(f"Battery at {voltage} mV, below {self._shutdown_mv} mV: shutting down")
            self._on_shutdown()
        elif voltage < self._warning_mv and not self._warned:
            self._warned = True
            logger.warning(f"Battery low: {voltage} mV")
            self._on_warning()
        elif voltage >= self._warning_mv:
            self._warned = False
        return self.state

    def _charger_status(self) -> Any:
        status = getattr(self._reader, 'status', None)
        return status() if callable(status) else None

    def _run(self):
        while not self._stop.is_set():
            try:
                self.measure()
            except Exception as error:
                logger.error(f"Reading the battery failed: {error}")
            self._stop.wait(self._interval)

    def start(self) -> None:
        self._thread = threading.Thread(target=self._run, name='battery.monitor', daemon=True)
        self._thread.start()

    def stop(self) -> Optional[threading.Thread]:
        self._stop.set()
        return self._thread


SENSORS = {
    'max17048': 'MAX17048 fuel gauge (Adafruit, SparkFun LiPo boards)',
    'ina219': 'INA219 current/voltage sensor',
    'bq25895': 'BQ25895 battery charger (charge control and charging state)',
    'simulator': 'Simulator, for trying it out',
}


class BatterySettings(BaseModel):
    driver: Literal['ina219', 'max17048', 'bq25895', 'simulator'] = Field('max17048', title='Sensor',
                                                               json_schema_extra={'setup': SENSORS})
    i2c_bus: int = Field(1, ge=0, le=20, title='I²C bus', description='Linux bus number (/dev/i2c-1 is 1)')
    shunt_ohms: float = Field(0.1, gt=0, title='Shunt resistor (ohms)', description='INA219 only')
    empty_voltage: int = Field(3000, ge=0, title='Empty at (mV)', description='Not used by the MAX17048')
    full_voltage: int = Field(4200, ge=0, title='Full at (mV)', description='Not used by the MAX17048')
    warning_voltage: int = Field(3300, ge=0, title='Warn below (mV)')
    shutdown_voltage: int = Field(3000, ge=0, title='Shut down below (mV)')
    interval_sec: float = Field(10, ge=1, le=600, title='Measure every (seconds)')
    charge_current_ma: int = Field(512, ge=64, le=2048, multiple_of=64, title='Charge current (mA)',
                                   description='BQ25895 only')
    charge_voltage_mv: int = Field(4192, ge=3840, le=4400, multiple_of=16, title='Charge voltage (mV)',
                                   description='BQ25895 only; 4192 for a normal LiPo/Li-ion cell. FIRE HAZARD above '
                                               '4200: only for cells made for it')
    precharge_current_ma: int = Field(128, ge=64, le=1024, multiple_of=64, title='Precharge current (mA)',
                                      description='BQ25895 only; while the battery is deeply discharged')
    termination_current_ma: int = Field(128, ge=64, le=1024, multiple_of=64, title='Termination current (mA)',
                                        description='BQ25895 only; charging ends when it falls below this')
    input_current_limit_ma: Optional[int] = Field(None, ge=100, le=3250, multiple_of=50,
                                                  title='Input current limit (mA)',
                                                  description='BQ25895 only; automatic by default')
    min_system_voltage_mv: int = Field(3500, ge=3000, le=3700, multiple_of=100, title='Minimum system voltage (mV)',
                                       description='BQ25895 only')
    temperature_limit_c: Literal[60, 80, 100, 120] = Field(80, title='Temperature limit of the charger (°C)',
                                                           description='BQ25895 only; it reduces the current above this')
    safety_timer_h: Literal[5, 8, 12, 20] = Field(12, title='Safety timer (hours)',
                                                  description='BQ25895 only; charging stops after this time')
    warning_action: Optional[ActionEntry] = Field(None, title='When the battery runs low')


class BatteryClaims:
    def __init__(self, ctx):
        self._ctx = ctx

    def claims(self) -> List[Claim]:
        driver = self._ctx.config.get('driver', default='max17048')
        if driver == 'simulator':
            return []
        return [Claim(resource=f"i2c{self._ctx.config.get('i2c_bus', default=1)}", owner='battery',
                      purpose=f'{driver} battery sensor', shared=True)]


class Battery(Plugin):
    """Battery monitor: state of charge, warning action and clean shutdown when it runs empty."""

    name = 'battery'
    setup_kind = 'peripheral'
    title = 'Battery'
    caution = ('Experimental, hardly tested on real hardware. Wrong charger settings can overcharge a battery, which can '
               'catch fire: use a battery with a protection circuit and watch the first charges.')
    interface_version = '1.4'
    needs = ('i2c',)
    requires = {'hardware': '>=3.0,<4'}
    extras = ('battery',)
    settings = BatterySettings

    state = event('state', BatteryState)

    def __init__(self):
        self._ctx: Any = None
        self._monitor: Optional[BatteryMonitor] = None

    def start(self, ctx) -> None:
        self._ctx = ctx
        ctx.modules.hardware.claims.register('battery', BatteryClaims(ctx))

    def ready(self) -> None:
        self._monitor = self._create_monitor(self._ctx.config.as_dict())
        self._monitor.start()

    def stop(self):
        thread = self._monitor.stop() if self._monitor is not None else None
        return [thread] if thread is not None else []

    def _reader(self, config) -> VoltageReader:
        driver = config.get('driver', 'max17048')
        bus = int(config.get('i2c_bus', 1))
        if driver == 'ina219':
            return Ina219Reader(float(config.get('shunt_ohms', 0.1)), bus)
        if driver == 'max17048':
            return Max17048Reader(bus)
        if driver == 'bq25895':
            return bq25895.Bq25895Reader(bq25895.ChargerSettings.from_config(config), bus)
        if driver == 'simulator':
            return SimulatedReader()
        raise ValueError(f"Unknown battery driver '{driver}' (known: ina219, max17048, bq25895, simulator)")

    def _create_monitor(self, config) -> BatteryMonitor:
        warning = config.get('warning_action')
        warning_action = self._ctx.actions.bind(warning, 'battery.warning_action', logger) if warning else None
        return BatteryMonitor(
            self._reader(config),
            empty_mv=int(config.get('empty_voltage', 3000)), full_mv=int(config.get('full_voltage', 4200)),
            warning_mv=int(config.get('warning_voltage', 3300)), shutdown_mv=int(config.get('shutdown_voltage', 3000)),
            interval_sec=float(config.get('interval_sec', 10)),
            on_state=lambda state: self._ctx.publish(self.state, state),
            on_warning=warning_action or (lambda: None),
            on_shutdown=self._shutdown)

    def _shutdown(self) -> None:
        try:
            self._ctx.modules.hardware.shutdown()
        except Exception as error:
            logger.error(f"Could not shut down: {error}")

    @query(path='/')
    def get_battery(self) -> Optional[BatteryState]:
        """Last battery reading, or null before the first one."""
        return self._monitor.state if self._monitor is not None else None
