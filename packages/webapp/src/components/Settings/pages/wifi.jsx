import { useCallback, useEffect, useRef, useState } from 'react';
import { Link as RouterLink } from 'react-router-dom';
import { useTranslation } from 'react-i18next';

import {
  Alert,
  Button,
  Card,
  CardContent,
  CardHeader,
  Checkbox,
  Chip,
  CircularProgress,
  Divider,
  FormControlLabel,
  List,
  ListItem,
  ListItemButton,
  ListItemText,
  Stack,
  TextField,
  Typography,
} from '@mui/material';

import LockIcon from '@mui/icons-material/Lock';

import request, { requestErrorCode, requestErrorMessage } from '../../../api/request';
import CliHint from '../cli-hint';

// The WiFi of the box (connection, hotspot, saved and visible networks), managed through the wifi plugin.
const WifiSettings = () => {
  const { t } = useTranslation();
  const [status, setStatus] = useState(undefined);
  const [networks, setNetworks] = useState([]);
  const [visible, setVisible] = useState(null);
  const [ssid, setSsid] = useState('');
  const [password, setPassword] = useState('');
  const [hidden, setHidden] = useState(false);
  const [forgetting, setForgetting] = useState(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState(null);
  // The network that was tried from this page: the result is shown at the form then, not at the top
  const [tried, setTried] = useState(null);
  const outcome = useRef(null);

  const load = useCallback(async () => {
    const { result } = await request('wifiStatus');
    // While the box switches networks it is out of reach: keep what is shown instead of calling the plugin off
    setStatus((previous) => result || (previous === undefined ? null : previous));
    if (result?.available) {
      const saved = await request('wifiNetworks');
      setNetworks(saved.result || []);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  const switching = status?.attempt?.state === 'connecting';
  useEffect(() => {
    if (!switching) return undefined;
    const timer = setInterval(load, 3000);
    return () => clearInterval(timer);
  }, [switching, load]);

  const failed = tried !== null && status?.attempt?.state === 'failed';
  useEffect(() => {
    if (!failed) return;
    setSsid((current) => current || tried);
    outcome.current?.scrollIntoView?.({ behavior: 'smooth', block: 'center' });
  }, [failed, tried]);

  const reason = (error) => (error.code === 'wifi_password' ? t('settings.wifi.wrong-password') : error.message);

  const run = async (command, args, success) => {
    setBusy(true);
    setMessage(null);
    const { result, error } = await request(command, args);
    setBusy(false);
    if (error) {
      setMessage({ severity: 'error', text: reason({ code: requestErrorCode(error), message: requestErrorMessage(error) }) || t('settings.wifi.error') });
      return false;
    }
    setMessage(success ? { severity: 'success', text: success } : null);
    return result;
  };

  const scan = async () => {
    const result = await run('wifiScan', { rescan: true });
    if (result) setVisible(result);
  };

  const connect = async () => {
    const result = await run('wifiConnect', { ssid, password: password || undefined, hidden });
    if (result) {
      const leaving = result.attempt?.state === 'connecting';
      setTried(leaving ? ssid : null);
      setMessage(leaving ? null : { severity: 'success', text: t('settings.wifi.connected-to', { ssid }) });
      setStatus(result);
      setPassword('');
      setSsid('');
      setHidden(false);
      load();
    }
  };

  const saveNetwork = async () => {
    const result = await run(
      'wifiSave',
      { ssid, password: password || undefined, hidden },
      t('settings.wifi.saved-for-later', { ssid }),
    );
    if (result) {
      setNetworks(result);
      setPassword('');
      setSsid('');
      setHidden(false);
    }
  };

  const forget = async (name) => {
    const result = await run('wifiForget', { name }, t('settings.wifi.forgotten', { name }));
    setForgetting(null);
    if (result) setNetworks(result);
  };

  const attemptResult = () => {
    const { attempt } = status;
    if (attempt?.state === 'connecting') {
      return <Alert severity="info">{t('settings.wifi.switching', { ssid: attempt.ssid, address: `${status.hostname}.local` })}</Alert>;
    }
    if (attempt?.state === 'failed') {
      return (
        <Alert severity="error">
          <Typography variant="body2">{t('settings.wifi.attempt-failed', { ssid: attempt.ssid })}</Typography>
          {attempt.message && <Typography variant="body2">{reason(attempt)}</Typography>}
        </Alert>
      );
    }
    return null;
  };

  const connection = () => {
    const result = tried === null && attemptResult();
    if (result) return result;
    if (status.hotspot.active) {
      return <Alert severity="info">{t('settings.wifi.on-hotspot')}</Alert>;
    }
    if (status.connected) {
      return (
        <Alert icon={false} severity="success">
          <Typography sx={{ fontWeight: 600 }} variant="body2">{t('settings.wifi.connected-to', { ssid: status.ssid })}</Typography>
          <Typography variant="body2">
            {[status.address, status.signal !== null && t('settings.wifi.signal', { signal: status.signal })]
              .filter(Boolean).join(' · ')}
          </Typography>
        </Alert>
      );
    }
    return <Alert severity="warning">{status.enabled ? t('settings.wifi.not-connected') : t('settings.wifi.radio-off')}</Alert>;
  };

  const hotspot = () => {
    const { hotspot: spot } = status;
    if (!spot.configured) {
      return <CliHint commands={['lauschctl setup autohotspot']} section="autohotspot" text={t('settings.wifi.hotspot-none')} />;
    }
    return (
      <Stack spacing={1}>
        <Stack direction="row" spacing={1} sx={{ alignItems: 'center', flexWrap: 'wrap' }}>
          <Typography sx={{ fontWeight: 600 }} variant="body2">{spot.ssid}</Typography>
          <Chip color={spot.active ? 'success' : 'default'} label={spot.active ? t('settings.wifi.hotspot-on') : t('settings.wifi.hotspot-off')} size="small" />
          <Chip label={spot.automatic ? t('settings.wifi.hotspot-automatic') : t('settings.wifi.hotspot-manual')} size="small" variant="outlined" />
        </Stack>
        {spot.active && spot.address &&
          <Alert icon={false} severity="info">{t('settings.wifi.hotspot-open', { ssid: spot.ssid, address: spot.address })}</Alert>}
        {!spot.automatic && <Typography color="text.secondary" variant="body2">{t('settings.wifi.hotspot-manual-help')}</Typography>}
      </Stack>
    );
  };

  const saved = () => (
    networks.filter((network) => !network.hotspot).length === 0
      ? <Typography variant="body2">{t('settings.wifi.none-saved')}</Typography>
      : (
        <List dense disablePadding>
          {networks.some((network) => network.active && !network.hotspot && network.name === forgetting) &&
            <Alert component="li" severity="warning">{t('settings.wifi.forget-active')}</Alert>}
          {networks.filter((network) => !network.hotspot).map((network) => (
            <ListItem
              disableGutters
              key={network.name}
              secondaryAction={forgetting === network.name
                ? (
                  <Stack direction="row" spacing={1}>
                    <Button color="error" disabled={busy} onClick={() => forget(network.name)} size="small">
                      {t('settings.wifi.forget-confirm')}
                    </Button>
                    <Button onClick={() => setForgetting(null)} size="small">{t('general.buttons.cancel')}</Button>
                  </Stack>
                )
                : <Button disabled={busy} onClick={() => setForgetting(network.name)} size="small">{t('settings.wifi.forget')}</Button>}
            >
              <ListItemText
                primary={network.ssid || network.name}
                secondary={[network.active && t('settings.wifi.in-use'), !network.active && network.in_range && t('settings.wifi.in-range')]
                  .filter(Boolean).join(' · ')}
              />
            </ListItem>
          ))}
        </List>
      )
  );

  const add = () => (
    <Stack spacing={2}>
      <Button disabled={busy} onClick={scan} sx={{ alignSelf: 'flex-start' }} variant="outlined">
        {busy && visible === null ? <CircularProgress size={18} /> : t('settings.wifi.scan')}
      </Button>
      {visible && status.hotspot.active && <Typography color="text.secondary" variant="body2">{t('settings.wifi.scan-old')}</Typography>}
      {visible && (visible.length === 0
        ? <Typography variant="body2">{t('settings.wifi.none-found')}</Typography>
        : (
          <List dense disablePadding sx={{ maxHeight: 240, overflow: 'auto' }}>
            {visible.map((network) => (
              <ListItemButton key={network.ssid} onClick={() => { setSsid(network.ssid); setHidden(false); }} selected={ssid === network.ssid}>
                <ListItemText
                  primary={network.ssid}
                  secondary={[t('settings.wifi.signal', { signal: network.signal }), network.known && t('settings.wifi.saved')]
                    .filter(Boolean).join(' · ')}
                />
                {network.security && <LockIcon fontSize="small" />}
              </ListItemButton>
            ))}
          </List>
        ))}
      <TextField
        label={t('settings.wifi.ssid')}
        onChange={(event) => setSsid(event.target.value)}
        size="small"
        value={ssid}
      />
      <TextField
        autoComplete="new-password"
        helperText={t('settings.wifi.password-help')}
        label={t('settings.wifi.password')}
        onChange={(event) => setPassword(event.target.value)}
        size="small"
        type="password"
        value={password}
      />
      <FormControlLabel
        control={<Checkbox checked={hidden} onChange={(event) => setHidden(event.target.checked)} />}
        label={t('settings.wifi.hidden')}
      />
      <Alert severity={status.hotspot.active ? 'info' : 'warning'}>
        {status.hotspot.active ? t('settings.wifi.hotspot-switch-warning') : t('settings.wifi.switch-warning')}
      </Alert>
      <Stack direction="row" spacing={1} sx={{ flexWrap: 'wrap' }} useFlexGap>
        <Button
          disabled={busy || switching || !ssid.trim() || (password.length > 0 && password.length < 8)}
          onClick={saveNetwork}
          variant="outlined"
        >
          {t('settings.wifi.save-for-later')}
        </Button>
        <Button
          disabled={busy || switching || !ssid.trim() || (password.length > 0 && password.length < 8)}
          onClick={connect}
          variant="contained"
        >
          {t('settings.wifi.connect')}
        </Button>
      </Stack>
    </Stack>
  );

  const body = () => {
    if (status === undefined) return <CircularProgress />;
    if (status === null) {
      return (
        <Stack spacing={2}>
          <Typography variant="body2">{t('settings.wifi.plugin-off')}</Typography>
          <Button component={RouterLink} sx={{ alignSelf: 'flex-start' }} to="/settings/plugins" variant="outlined">
            {t('settings.sections.plugins.title')}
          </Button>
        </Stack>
      );
    }
    if (!status.available) return <Alert severity="info">{t('settings.wifi.unavailable')}</Alert>;
    return (
      <Stack spacing={2}>
        {status.cable &&
          <Alert icon={false} severity="info">{t('settings.wifi.cable', { address: status.cable })}</Alert>}
        {connection()}
        <Typography sx={{ fontWeight: 600 }} variant="subtitle2">{t('settings.wifi.hotspot')}</Typography>
        {hotspot()}
        <Divider />
        <Typography sx={{ fontWeight: 600 }} variant="subtitle2">{t('settings.wifi.saved-networks')}</Typography>
        {saved()}
        <Divider />
        <Typography sx={{ fontWeight: 600 }} variant="subtitle2">{t('settings.wifi.add')}</Typography>
        {add()}
        {tried !== null && (
          <div ref={outcome}>
            {status.attempt?.state === 'connected'
              ? <Alert severity="success">{t('settings.wifi.connected-to', { ssid: status.attempt.ssid })}</Alert>
              : attemptResult()}
          </div>
        )}
        {message && <Alert severity={message.severity}>{message.text}</Alert>}
      </Stack>
    );
  };

  return (
    <Card>
      <CardHeader title={t('settings.wifi.title')} />
      <Divider />
      <CardContent>{body()}</CardContent>
    </Card>
  );
};

export default WifiSettings;
