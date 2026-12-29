import { useState } from 'react';
import { useTranslation } from 'react-i18next';

import {
  Button,
  Card,
  CardContent,
  CardHeader,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Divider,
  IconButton,
  TextField,
  Typography,
} from '@mui/material';
import EditIcon from '@mui/icons-material/Edit';

import PhoneChoice from '../../PhoneAudio/phone-choice';
import usePhoneAudio from '../../PhoneAudio/use-phone-audio';
import CliHint from '../cli-hint';

const EditPhone = ({ onClose, phone, run }) => {
  const { t } = useTranslation();
  const [name, setName] = useState(phone.name);

  const finish = (command, args) => {
    onClose();
    run(command, { phone: phone.id, ...args });
  };

  return (
    <Dialog fullWidth maxWidth="xs" onClose={onClose} open>
      <DialogTitle>{phone.name}</DialogTitle>
      <DialogContent>
        <TextField
          fullWidth
          label={t('phone-audio.name')}
          margin="dense"
          onChange={(event) => setName(event.target.value)}
          value={name}
        />
        <Typography color="textSecondary" variant="body2">{t('phone-audio.forget-help')}</Typography>
      </DialogContent>
      <DialogActions>
        <Button color="error" onClick={() => finish('phoneAudioForget')}>{t('phone-audio.forget')}</Button>
        <Button onClick={onClose}>{t('general.buttons.cancel')}</Button>
        <Button onClick={() => finish('phoneAudioRename', { name })}>{t('general.buttons.save')}</Button>
      </DialogActions>
    </Dialog>
  );
};

// Phones that play over Bluetooth: choose, pair, rename and remove them.
const PhoneAudioSettings = () => {
  const { t } = useTranslation();
  const { error, run, status } = usePhoneAudio();
  const [editing, setEditing] = useState(null);

  if (status === undefined) return null;

  return (
    <Card>
      <CardHeader title={t('phone-audio.title')} />
      <Divider />
      <CardContent>
        <Typography sx={{ marginBottom: 1 }} variant="body2">{t('phone-audio.help')}</Typography>
        {status?.available
          ? (
            <PhoneChoice
              error={error}
              extra={(phone) => (
                <IconButton
                  aria-label={t('phone-audio.edit', { name: phone.name })}
                  onClick={() => setEditing(phone)}
                >
                  <EditIcon />
                </IconButton>
              )}
              run={run}
              status={status}
            />
          )
          : <CliHint commands={['lauschctl setup bluetooth']} section="phones" text={t('phone-audio.setup')} />}
        {editing && <EditPhone onClose={() => setEditing(null)} phone={editing} run={run} />}
      </CardContent>
    </Card>
  );
};

export default PhoneAudioSettings;
