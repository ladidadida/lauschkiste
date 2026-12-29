import { useTranslation } from 'react-i18next';

import {
  Alert,
  Button,
  CircularProgress,
  FormControlLabel,
  Radio,
  RadioGroup,
  Stack,
  Typography,
} from '@mui/material';

import { Countdown } from '../general';

const phoneState = ({ connected, connecting, playing }) => {
  if (connecting) return 'connecting';
  if (playing) return 'playing';
  return connected ? 'connected' : 'away';
};

const PhoneLabel = ({ phone }) => {
  const { t } = useTranslation();
  const state = phoneState(phone);
  return (
    <Stack direction="row" spacing={1} sx={{ alignItems: 'center' }}>
      <span>{phone.name}</span>
      {state === 'connecting' && <CircularProgress size={14} />}
      <Typography color={state === 'playing' ? 'primary' : 'textSecondary'} component="span" variant="body2">
        {t(`phone-audio.state.${state}`)}
      </Typography>
    </Stack>
  );
};

// Which phone may play through the box, and pairing a new one. `extra(phone)` is shown behind a phone.
const PhoneChoice = ({ error, extra, run, status }) => {
  const { t } = useTranslation();
  const { choice, pairing_seconds: pairing, phones, unreachable } = status;
  const missing = phones.find(({ id }) => id === unreachable);
  const connecting = phones.find((phone) => phone.connecting);

  return (
    <Stack spacing={1}>
      <RadioGroup
        aria-label={t('phone-audio.title')}
        onChange={(event) => run('phoneAudioSelect', { phone: event.target.value })}
        value={connecting?.id || choice}
      >
        {phones.map((phone) => (
          <Stack direction="row" key={phone.id} sx={{ alignItems: 'center', justifyContent: 'space-between' }}>
            <FormControlLabel control={<Radio />} label={<PhoneLabel phone={phone} />} value={phone.id} />
            {extra?.(phone)}
          </Stack>
        ))}
        {phones.length > 0 &&
          <FormControlLabel control={<Radio />} label={t('phone-audio.auto')} value="auto" />
        }
        {phones.length > 0 &&
          <FormControlLabel control={<Radio />} label={t('phone-audio.off')} value="off" />
        }
      </RadioGroup>
      {missing && <Alert severity="warning">{t('phone-audio.unreachable', { name: missing.name })}</Alert>}
      {error && <Alert severity="error">{error}</Alert>}
      {pairing != null
        ? (
          <Alert
            action={<Button color="inherit" onClick={() => run('phoneAudioStopPairing')} size="small">
              {t('general.buttons.cancel')}
            </Button>}
            severity="info"
          >
            {t('phone-audio.pairing')} <Countdown seconds={pairing} />
          </Alert>
        )
        : (
          <Button onClick={() => run('phoneAudioPair')} sx={{ alignSelf: 'flex-start' }} variant="outlined">
            {t('phone-audio.pair')}
          </Button>
        )}
    </Stack>
  );
};

export default PhoneChoice;
