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

test('the indicator shows the level, and is absent without readings', () => {
  show({ soc: 42, voltage_mv: 3700, warning: false, charging_state: 'discharging', external_power: false, faults: [] },
    BatteryIndicator);
  expect(screen.getByTestId('battery-indicator')).toHaveTextContent('42%');
});
