"""BQ25895 charger driver and the battery monitor with a charger, against a fake register file."""

import pytest
from pydantic import ValidationError

from lauschkiste_plugin_peripherals.battery import BatteryMonitor, BatterySettings
from lauschkiste_plugin_peripherals.bq25895 import Bq25895Reader, ChargerSettings, decode_faults

RESET = {0x00: 0x3F, 0x02: 0x3D, 0x03: 0x1A, 0x04: 0x20, 0x05: 0x13, 0x06: 0x5E, 0x07: 0x9D, 0x08: 0x73,
         0x09: 0x44, 0x0A: 0x93, 0x0B: 0, 0x0C: 0, 0x0E: 0, 0x11: 0, 0x12: 0, 0x14: 0b00111000}


class FakeBus:
    def __init__(self):
        self.registers = dict(RESET)
        self.writes = []
        self.fault_reads = []

    def read_byte_data(self, address, register):
        assert address == 0x6A
        if register == 0x0C and self.fault_reads:
            return self.fault_reads.pop(0)
        return self.registers.get(register, 0)

    def write_byte_data(self, address, register, value):
        self.writes.append((register, value))
        self.registers[register] = value

    def reset(self):
        self.registers = dict(RESET)


def reader(bus=None, **settings):
    bus = bus or FakeBus()
    return Bq25895Reader(ChargerSettings(**settings), smbus=bus), bus


def test_default_settings_are_written_and_the_fixed_ones_are_enforced():
    _, bus = reader()
    r = bus.registers
    assert r[0x04] & 0x7F == 512 // 64
    assert r[0x06] >> 2 == (4192 - 3840) // 16
    assert r[0x05] == ((128 // 64 - 1) << 4) | (128 // 64 - 1)
    assert (r[0x03] >> 1) & 0b111 == 5 and r[0x03] & 0x10 and not r[0x03] & 0x20  # 3.5 V, charging on, boost off
    assert r[0x07] & 0b00110000 == 0          # watchdog off
    assert r[0x07] & 0x08                     # safety timer on
    assert (r[0x07] >> 1) & 0b11 == 2         # 12 h
    assert r[0x08] & 0b11 == 1                # 80 °C
    assert not r[0x02] & 0b00001100           # no HVDCP, no MaxCharge
    assert r[0x02] & 0x01 and r[0x02] & 0x10  # automatic input limit: detection and optimiser on
    assert r[0x00] == 0x3F                    # the input limit register is left to the detection


def test_every_setting_takes_effect():
    _, bus = reader(charge_current_ma=1024, charge_voltage_mv=4352, precharge_current_ma=256,
                    termination_current_ma=192, input_current_limit_ma=1500, min_system_voltage_mv=3300,
                    temperature_limit_c=100, safety_timer_h=8)
    r = bus.registers
    assert r[0x04] & 0x7F == 16
    assert r[0x06] >> 2 == (4352 - 3840) // 16
    assert r[0x05] == (3 << 4) | 2
    assert (r[0x03] >> 1) & 0b111 == 3
    assert r[0x00] & 0x3F == (1500 - 100) // 50
    assert not r[0x02] & 0x01 and not r[0x02] & 0x10  # a fixed limit: no detection
    assert r[0x08] & 0b11 == 2
    assert (r[0x07] >> 1) & 0b11 == 1


def test_a_charger_that_reset_gets_its_settings_again_but_only_then():
    r, bus = reader()
    bus.writes.clear()
    r.read()
    assert bus.writes == []
    bus.reset()
    r.read()
    assert bus.writes and bus.registers[0x04] & 0x7F == 8 and bus.registers[0x07] & 0b00110000 == 0


def test_refuses_another_chip():
    bus = FakeBus()
    bus.registers[0x14] = 0
    with pytest.raises(RuntimeError, match='No BQ25895'):
        Bq25895Reader(ChargerSettings(), smbus=bus)


def test_charging_states_power_current_and_voltage():
    r, bus = reader()
    bus.registers.update({0x0E: (3900 - 2304) // 20})
    assert (r.read().charging_state, r.status().external_power) == ('discharging', False)
    assert r.status().voltage_mv == 2304 + ((3900 - 2304) // 20) * 20  # 3884: 20 mV steps
    bus.registers.update({0x0B: 0b010_10_1_0_0, 0x11: 0x80 | 50, 0x12: 10})  # USB CDP, fast charging
    status = r.read()
    assert (status.charging_state, status.external_power, status.charge_current_ma) == ('charging', True, 500)
    assert (status.vbus_mv, status.system_mv) == (2600 + 50 * 100, 2304)
    bus.registers.update({0x0F: 70})
    assert r.read().system_mv == 2304 + 70 * 20
    bus.registers.update({0x0B: 0b010_11_1_0_0})
    assert r.read().charging_state == 'full' and r.status().charge_current_ma == 0
    bus.registers.update({0x0B: 0b010_00_1_0_0})
    assert r.read().charging_state == 'not_charging'
    bus.registers.update({0x11: 0})
    assert r.read().vbus_mv == 0


def test_the_monitor_reports_voltages_and_the_current_of_a_sensor_that_measures_it():
    r, bus = reader()
    bus.registers.update({0x0B: 0b010_10_1_0_0, 0x11: 0x80 | 24, 0x0F: 80})
    state = monitor(r)[0].measure()
    assert (state.vbus_mv, state.system_voltage_mv, state.discharge_current_ma) == (5000, 3904, None)

    class Ina:
        def voltage_mv(self):
            return 3900

        def current_ma(self):
            return 420
    assert monitor(Ina())[0].measure().discharge_current_ma == 420


def test_faults_are_decoded_and_read_twice_because_the_register_latches():
    assert decode_faults(0) == []
    assert decode_faults(0b0011_0000 | 0b011) == ['safety_timer', 'ntc_hot']
    assert decode_faults(0b1100_1000 | 0b0010_0000) == ['watchdog', 'boost', 'thermal_shutdown', 'battery_overvoltage']
    r, bus = reader()
    bus.fault_reads = [0b0001_0000, 0]  # an old fault, then fine
    assert r.read().faults == []
    bus.fault_reads = [0, 0b0010_0010]
    assert r.read().faults == ['thermal_shutdown', 'ntc_cold']


def monitor(bus_reader, **kw):
    calls = {'warning': 0, 'shutdown': 0, 'states': []}
    m = BatteryMonitor(bus_reader, empty_mv=3000, full_mv=4200, warning_mv=3300, shutdown_mv=3000, interval_sec=1,
                       on_state=calls['states'].append, on_warning=lambda: calls.__setitem__('warning', calls['warning'] + 1),
                       on_shutdown=lambda: calls.__setitem__('shutdown', calls['shutdown'] + 1))
    return m, calls


def test_no_warning_and_no_shutdown_on_external_power():
    r, bus = reader()
    bus.registers.update({0x0E: (2900 - 2304) // 20, 0x0B: 0b010_10_1_0_0, 0x11: 0x80})
    m, calls = monitor(r)
    state = m.measure()
    assert (calls['warning'], calls['shutdown'], state.warning) == (0, 0, False)
    assert state.charging_state == 'charging' and state.external_power is True
    bus.registers.update({0x0B: 0, 0x11: 0})  # unplugged: the low battery counts again
    m.measure()
    assert calls['shutdown'] == 1


def test_a_full_battery_is_a_hundred_percent_and_other_sensors_keep_working():
    r, bus = reader()
    bus.registers.update({0x0E: (4180 - 2304) // 20, 0x0B: 0b010_11_1_0_0, 0x11: 0x80})
    m, _ = monitor(r)
    assert m.measure().soc == 100

    class Plain:
        def voltage_mv(self):
            return 3900
    state = monitor(Plain())[0].measure()
    assert state.charging_state is None and state.faults == [] and state.soc == 75


def test_settings_reject_unsafe_values_and_default_to_cautious_ones():
    defaults = BatterySettings()
    assert (defaults.charge_current_ma, defaults.charge_voltage_mv, defaults.input_current_limit_ma) == (512, 4192, None)
    for bad in ({'charge_current_ma': 4096}, {'charge_voltage_mv': 4608}, {'charge_current_ma': 100},
                {'temperature_limit_c': 90}, {'safety_timer_h': 24}, {'input_current_limit_ma': 50}):
        with pytest.raises(ValidationError):
            BatterySettings(**bad)
    assert ChargerSettings.from_config({'input_current_limit_ma': 0}).input_current_limit_ma is None


def test_a_new_optional_field_in_a_nullable_result_is_a_minor_change():
    from lauschkiste.framework.interfaces import MINOR, _compare_schema
    old = {'anyOf': [{'type': 'object', 'properties': {'a': {'type': 'integer'}}, 'required': ['a']}, {'type': 'null'}]}
    new = {'anyOf': [{'type': 'object', 'properties': {'a': {'type': 'integer'}, 'b': {'type': 'string'}},
                      'required': ['a']}, {'type': 'null'}]}
    assert _compare_schema(old, new, 'output', 'x', []) == MINOR


def test_a_dropped_bus_transfer_is_tried_again(monkeypatch):
    from lauschkiste_plugin_peripherals import bq25895
    monkeypatch.setattr(bq25895, 'BUS_RETRY_PAUSE', 0)
    bus = FakeBus()
    failures = {'left': 2}
    real = bus.read_byte_data

    def flaky(address, register):
        if failures['left']:
            failures['left'] -= 1
            raise OSError(5, 'Input/output error')
        return real(address, register)

    bus.read_byte_data = flaky
    assert reader(bus)[0].read().charging_state == 'discharging'


def test_a_bus_that_keeps_failing_still_raises(monkeypatch):
    from lauschkiste_plugin_peripherals import bq25895
    monkeypatch.setattr(bq25895, 'BUS_RETRY_PAUSE', 0)
    bus = FakeBus()
    calls = []

    def dead(address, register):
        calls.append(register)
        raise OSError(121, 'Remote I/O error')

    bus.read_byte_data = dead
    with pytest.raises(OSError):
        reader(bus)
    assert len(calls) == bq25895.BUS_ATTEMPTS


def test_a_charge_voltage_above_that_of_a_normal_cell_is_warned_about(caplog):
    reader()
    assert 'catch fire' not in caplog.text
    reader(charge_voltage_mv=4352)
    assert 'catch fire' in caplog.text
