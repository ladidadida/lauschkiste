import { useContext } from 'react';
import { useTranslation } from 'react-i18next';

import {
  ListItem,
  ListItemText,
  ListItemAvatar,
  Avatar,
  Typography,
} from '@mui/material';

import BatteryIcon from '../helpers/battery-icon';
import { isCharging } from '../../general/battery-indicator';
import PubSubContext from '../../../context/pubsub/context';
import { BATTERY_TOPIC } from '../../../config';

// Shown while the battery plugin publishes readings. With a charger (BQ25895) also what it is doing.
const StatusBattery = () => {
  const { t } = useTranslation();
  const { state: { [BATTERY_TOPIC]: battery } } = useContext(PubSubContext);

  if (!battery) {
    return null;
  }

  const hasCharger = battery.charging_state != null;
  const details = [];
  if (hasCharger) {
    details.push(t(`settings.status.battery.state.${battery.charging_state}`));
    details.push(t(battery.external_power
      ? 'settings.status.battery.external-power'
      : 'settings.status.battery.no-external-power'));
    if (battery.charging_state === 'charging') {
      details.push(t('settings.status.battery.charge-current', { current: battery.charge_current_ma }));
    }
    if (battery.external_power && battery.vbus_mv) {
      details.push(t('settings.status.battery.input-voltage', { voltage: (battery.vbus_mv / 1000).toFixed(1) }));
    }
    if (battery.system_voltage_mv) {
      details.push(t('settings.status.battery.system-voltage', { voltage: (battery.system_voltage_mv / 1000).toFixed(2) }));
    }
  }
  if (battery.discharge_current_ma != null) {
    details.push(t(battery.discharge_current_ma < 0
      ? 'settings.status.battery.charge-current'
      : 'settings.status.battery.discharge-current', { current: Math.abs(battery.discharge_current_ma) }));
  }

  return (
    <ListItem disableGutters>
      <ListItemAvatar>
        <Avatar>
          <BatteryIcon soc={battery.soc} charging={isCharging(battery)} />
        </Avatar>
      </ListItemAvatar>
      <ListItemText
        primary={`${battery.soc}% (${(battery.voltage_mv / 1000).toFixed(2)} V)`}
        secondary={(
          <>
            {t('settings.status.battery.title')}
            {details.length > 0 && <Typography component="span" display="block" variant="body2">{details.join(' · ')}</Typography>}
            {battery.faults?.length > 0 && (
              <Typography color="error" component="span" display="block" variant="body2">
                {`${t('settings.status.battery.faults.title')}: ${battery.faults.map((fault) => t(`settings.status.battery.faults.${fault}`)).join(', ')}`}
              </Typography>
            )}
          </>
        )}
        slotProps={{ secondary: { component: 'div' } }}
      />
    </ListItem>
  );
};

export default StatusBattery;
