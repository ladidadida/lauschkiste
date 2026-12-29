import { useState } from 'react';
import { useTranslation } from 'react-i18next';

import {
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  IconButton,
} from '@mui/material';
import SmartphoneIcon from '@mui/icons-material/Smartphone';

import PhoneChoice from '../../PhoneAudio/phone-choice';
import usePhoneAudio from '../../PhoneAudio/use-phone-audio';

// Which phone may play through the box; only there when the plugin runs and Bluetooth works.
const PhoneSource = () => {
  const { t } = useTranslation();
  const { error, run, status } = usePhoneAudio();
  const [open, setOpen] = useState(false);

  if (!status?.available) return null;
  const connected = status.phones.some((phone) => phone.connected);

  return (
    <>
      <IconButton
        aria-label={t('phone-audio.title')}
        color={connected ? 'primary' : undefined}
        onClick={() => setOpen(true)}
        title={t('phone-audio.title')}
      >
        <SmartphoneIcon />
      </IconButton>
      <Dialog fullWidth maxWidth="xs" onClose={() => setOpen(false)} open={open}>
        <DialogTitle>{t('phone-audio.title')}</DialogTitle>
        <DialogContent>
          <PhoneChoice error={error} run={run} status={status} />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpen(false)}>{t('general.buttons.close')}</Button>
        </DialogActions>
      </Dialog>
    </>
  );
};

export default PhoneSource;
