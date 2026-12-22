import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';

import {
  Alert,
  Button,
  Card,
  CardContent,
  CardHeader,
  CircularProgress,
  Divider,
  List,
  ListItem,
  ListItemText,
  Stack,
  Typography,
} from '@mui/material';

import request, { requestErrorMessage } from '../../../utils/request';

const formatDate = (value) => (value ? new Date(value).toLocaleString() : '');
const formatSize = (bytes) => (bytes < 1024 * 1024 ? `${Math.max(1, Math.round(bytes / 1024))} KB`
  : `${(bytes / 1024 / 1024).toFixed(1)} MB`);

// Test the connection to the Nextcloud and back up by hand; shows the last result and the backups on the server.
const BackupPanel = () => {
  const { t } = useTranslation();
  const [status, setStatus] = useState(undefined);
  const [backups, setBackups] = useState(null);
  const [busy, setBusy] = useState('');
  const [message, setMessage] = useState(null);

  const refresh = useCallback(async () => {
    const { result } = await request('backupStatus');
    setStatus(result || null);
    if (result?.configured) {
      const { result: list } = await request('backupList');
      setBackups(list || null);
    } else {
      setBackups(null);
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const run = async (command, name, success) => {
    setBusy(name);
    setMessage(null);
    const { error } = await request(command);
    setBusy('');
    if (error) setMessage({ severity: 'error', text: requestErrorMessage(error) || t('settings.backup.error') });
    else setMessage({ severity: 'success', text: success });
    refresh();
  };

  const body = () => {
    if (status === undefined) return <CircularProgress />;
    if (status === null) return <Typography variant="body2">{t('settings.backup.plugin-off')}</Typography>;
    return (
      <Stack spacing={2}>
        <Typography variant="body2">{t('settings.backup.help')}</Typography>
        <Stack direction="row" spacing={1}>
          <Button disabled={!!busy || !status.configured} onClick={() => run('backupCheck', 'check', t('settings.backup.check-ok'))}
            startIcon={busy === 'check' ? <CircularProgress size={16} /> : null} variant="outlined">
            {t('settings.backup.check')}
          </Button>
          <Button disabled={!!busy || !status.configured} onClick={() => run('backupRun', 'run', t('settings.backup.run-ok'))}
            startIcon={busy === 'run' ? <CircularProgress size={16} /> : null} variant="contained">
            {t('settings.backup.run')}
          </Button>
        </Stack>
        {!status.configured && <Alert severity="info">{t('settings.backup.not-configured')}</Alert>}
        {message && <Alert severity={message.severity}>{message.text}</Alert>}
        {status.last_success &&
          <Typography variant="body2">
            {t('settings.backup.last-success', { date: formatDate(status.last_success) })}
          </Typography>}
        {status.last_error &&
          <Alert severity="warning">{t('settings.backup.last-error', { error: status.last_error })}</Alert>}
        {backups && backups.length === 0 && <Typography variant="body2">{t('settings.backup.none')}</Typography>}
        {backups && backups.length > 0 &&
          <List dense disablePadding>
            {backups.map((backup) => (
              <ListItem disableGutters key={backup.name}>
                <ListItemText primary={backup.name}
                  secondary={[formatDate(backup.modified), formatSize(backup.size)].filter(Boolean).join(' · ')} />
              </ListItem>
            ))}
          </List>}
      </Stack>
    );
  };

  return (
    <Card sx={{ marginTop: 2 }}>
      <CardHeader title={t('settings.backup.title')} />
      <Divider />
      <CardContent>{body()}</CardContent>
    </Card>
  );
};

export default BackupPanel;
