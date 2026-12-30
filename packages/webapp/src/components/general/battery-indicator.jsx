import { useContext } from 'react';
import { useTranslation } from 'react-i18next';

import { Box } from '@mui/material';

import BatteryIcon from '../Settings/helpers/battery-icon';
import PubSubContext from '../../context/pubsub/context';
import { BATTERY_TOPIC } from '../../config';

const isCharging = (battery) => ['charging', 'full'].includes(battery.charging_state);

// A small battery symbol with the charge level; nothing while no battery plugin publishes readings.
const BatteryIndicator = ({ sx }) => {
  const { t } = useTranslation();
  const { state: { [BATTERY_TOPIC]: battery } } = useContext(PubSubContext);

  if (!battery) {
    return null;
  }

  const alarm = battery.warning || battery.faults?.length > 0;

  return (
    <Box
      aria-label={t('settings.status.battery.indicator', { soc: battery.soc })}
      data-testid="battery-indicator"
      role="img"
      sx={{
        alignItems: 'center',
        display: 'inline-flex',
        fontSize: '0.9rem',
        gap: 0.5,
        ...sx,
        ...(alarm && { color: 'error.main' }),
      }}
      title={t('settings.status.battery.indicator', { soc: battery.soc })}
    >
      <BatteryIcon soc={battery.soc} charging={isCharging(battery)} />
      {`${battery.soc}%`}
    </Box>
  );
};

export { isCharging };
export default BatteryIndicator;
