import { useContext } from 'react';
import { useTranslation } from 'react-i18next';

import { Alert, Button } from '@mui/material';

import PlayerContext from '../../context/player/context';
import { PLAYER_STATUS_TOPIC } from '../../config';
import usePhoneAudio from '../PhoneAudio/use-phone-audio';

// A phone is connected while the box plays: it only gets the box when someone switches.
const PhoneNotice = () => {
  const { t } = useTranslation();
  const { state: { [PLAYER_STATUS_TOPIC]: playerstatus } } = useContext(PlayerContext);
  const { error, run, status } = usePhoneAudio();
  const phone = status?.phones.find(({ connected }) => connected);

  if (!phone || playerstatus?.state !== 'play' || playerstatus.provider === 'phone') return null;
  return (
    <Alert
      action={<Button color="inherit" onClick={() => run('phoneAudioPlay')} size="small">
        {t('phone-audio.switch')}
      </Button>}
      severity={error ? 'error' : 'info'}
      sx={{ margin: 1, width: '100%' }}
    >
      {error || t('phone-audio.waiting', { name: phone.name })}
    </Alert>
  );
};

export default PhoneNotice;
