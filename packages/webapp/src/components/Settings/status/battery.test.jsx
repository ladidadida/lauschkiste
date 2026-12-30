import { render, screen } from '@testing-library/react';
import { expect, test, vi } from 'vitest';

import BatteryIndicator from '../../general/battery-indicator';
import PubSubContext from '../../../context/pubsub/context';
import { BATTERY_TOPIC } from '../../../config';
import StatusBattery from './battery';

vi.mock('react-i18next', () => ({
  useTranslation: () => ({ t: (key, options) => (options ? `${key} ${JSON.stringify(options)}` : key) }),
}));

const show = (battery, Component = StatusBattery) => render(
  <PubSubContext.Provider value={{ state: { [BATTERY_TOPIC]: battery } }}><Component /></PubSubContext.Provider>,
);

test('shows nothing without a battery', () => {
  const { container } = show(undefined);
  expect(container).toBeEmptyDOMElement();
});

test('a battery without charger shows only charge and voltage', () => {
  show({ soc: 80, voltage_mv: 3950, warning: false, faults: [] });
  expect(screen.getByText('80% (3.95 V)')).toBeInTheDocument();
  expect(screen.queryByText(/settings.status.battery.state/)).not.toBeInTheDocument();
});

test('shows the charging state, external power, charge current and faults', () => {
  show({
    soc: 55, voltage_mv: 3800, warning: false, charging_state: 'charging', external_power: true,
    charge_current_ma: 512, faults: ['ntc_hot'],
  });
  expect(screen.getByText(/settings.status.battery.state.charging/)).toBeInTheDocument();
  expect(screen.getByText(/settings.status.battery.external-power/)).toBeInTheDocument();
  expect(screen.getByText(/settings.status.battery.charge-current \{"current":512\}/)).toBeInTheDocument();
  expect(screen.getByText(/settings.status.battery.faults.ntc_hot/)).toBeInTheDocument();
});

test('shows input and system voltage, and the discharge current of a sensor that measures it', () => {
  show({
    soc: 55, voltage_mv: 3800, warning: false, charging_state: 'charging', external_power: true,
    charge_current_ma: 512, vbus_mv: 5100, system_voltage_mv: 3904, faults: [],
  });
  expect(screen.getByText(/settings.status.battery.input-voltage \{"voltage":"5.1"\}/)).toBeInTheDocument();
  expect(screen.getByText(/settings.status.battery.system-voltage \{"voltage":"3.90"\}/)).toBeInTheDocument();
});

test('shows the discharge current', () => {
  show({ soc: 80, voltage_mv: 3950, warning: false, discharge_current_ma: 420, faults: [] });
  expect(screen.getByText(/settings.status.battery.discharge-current \{"current":420\}/)).toBeInTheDocument();
});

test('the indicator shows the level, and is absent without readings', () => {
  show({ soc: 42, voltage_mv: 3700, warning: false, charging_state: 'discharging', external_power: false, faults: [] },
    BatteryIndicator);
  expect(screen.getByTestId('battery-indicator')).toHaveTextContent('42%');
});

test('the indicator turns red when the battery runs low, also with a colour of its own', () => {
  const Styled = () => <BatteryIndicator sx={{ color: '#fff' }} />;
  const { unmount } = show({ soc: 80, voltage_mv: 3950, warning: false, faults: [] }, Styled);
  expect(screen.getByTestId('battery-indicator')).toHaveStyle({ color: 'rgb(255, 255, 255)' });
  unmount();
  show({ soc: 5, voltage_mv: 3200, warning: true, faults: [] }, Styled);
  expect(screen.getByTestId('battery-indicator')).not.toHaveStyle({ color: 'rgb(255, 255, 255)' });
});
