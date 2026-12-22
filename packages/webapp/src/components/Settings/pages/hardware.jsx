import { useEffect, useRef, useState } from 'react';
import { Link as RouterLink } from 'react-router-dom';
import { useTranslation } from 'react-i18next';

import {
  Alert,
  Button,
  Card,
  CardContent,
  CardHeader,
  Chip,
  CircularProgress,
  Collapse,
  Divider,
  FormControlLabel,
  Stack,
  Switch,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Typography,
} from '@mui/material';

import request from '../../../utils/request';
import { initSockets } from '../../../sockets';
import { pluginName } from '../../../utils/plugin-name';
import CliHint from '../cli-hint';
import { useRestart } from '../restart';
import SettingsPage from './page';

const usage = (users) => users.map(({ owner, purpose }) => (purpose ? `${owner}: ${purpose}` : owner)).join(', ');

const PinTable = ({ pins }) => {
  const { t } = useTranslation();
  return (
    <Table size="small">
      <TableHead>
        <TableRow>
          <TableCell>{t('settings.hardware.pin')}</TableCell>
          <TableCell>{t('settings.hardware.functions')}</TableCell>
          <TableCell>{t('settings.hardware.used-by')}</TableCell>
        </TableRow>
      </TableHead>
      <TableBody>
        {pins.map((pin) => (
          <TableRow key={pin.id} sx={pin.conflict ? { bgcolor: 'error.dark' } : undefined}>
            <TableCell>{pin.label}</TableCell>
            <TableCell>{pin.functions.filter((name) => name !== 'gpio').join(', ')}</TableCell>
            <TableCell>{usage(pin.used_by)}</TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
};

const BUTTON_TOPIC = 'gpio_controls.button';

const isSupply = (pin) => pin.functions.some((name) => name === 'ground' || name === 'power');

// Live test of GPIO buttons: each lights up while held and counts its presses. Free pins are listened to as well,
// so a button that is not configured yet shows which pin it is wired to.
const ButtonTest = () => {
  const { t } = useTranslation();
  const [available, setAvailable] = useState(false);
  const [pullUp, setPullUp] = useState(true);
  const [live, setLive] = useState({});
  const count = useRef({});

  useEffect(() => {
    request('gpioButtons').then(({ result }) => {
      setAvailable(Boolean(result));
      setLive((previous) => ({
        ...Object.fromEntries((result || []).map(({ name, pin, pressed }) => [name, { pin, pressed, configured: true, count: 0 }])),
        ...previous,
      }));
    });
  }, []);

  useEffect(() => {
    if (!available) return undefined;
    request('gpioProbe', { enabled: true, pull_up: pullUp });
    return () => { request('gpioProbe', { enabled: false, pull_up: pullUp }); };
  }, [available, pullUp]);

  useEffect(() => initSockets({
    events: [BUTTON_TOPIC],
    // Applied in order, so a quick press and release both arrive
    setState: (update) => {
      const event = update({})[BUTTON_TOPIC];
      if (!event) return;
      if (event.pressed) count.current[event.name] = (count.current[event.name] || 0) + 1;
      setLive((previous) => ({
        ...previous,
        [event.name]: {
          ...previous[event.name], pressed: event.pressed, configured: event.configured, count: count.current[event.name] || 0,
        },
      }));
    },
  }), []);

  if (!available) return null;
  const entries = Object.entries(live);
  return (
    <Card>
      <CardHeader subheader={t('settings.hardware.test-buttons-help')} title={t('settings.hardware.test-buttons')} />
      <Divider />
      <CardContent>
        <Stack spacing={1}>
          <FormControlLabel
            control={<Switch checked={!pullUp} onChange={(event) => setPullUp(!event.target.checked)} />}
            label={t('settings.hardware.wired-to-3v3')}
          />
          <Stack direction="row" spacing={1} sx={{ flexWrap: 'wrap', gap: 1 }}>
            {entries.map(([name, { pressed = false, count: presses = 0, configured, pin }]) => (
              <Chip
                color={pressed ? 'success' : 'default'}
                key={name}
                label={`${configured ? `${name} (${pin || name})` : `${name} – ${t('settings.hardware.not-configured')}`}: ${
                  pressed ? t('settings.hardware.pressed') : t('settings.hardware.released')} · ${presses}×`}
                variant={pressed ? 'filled' : 'outlined'}
              />
            ))}
          </Stack>
        </Stack>
      </CardContent>
    </Card>
  );
};

// The device, pending boot changes, conflicts and the pin map.
const HardwareSettings = () => {
  const { t } = useTranslation();
  const [state, setState] = useState(undefined);
  const [showAll, setShowAll] = useState(false);
  const [enabled, setEnabled] = useState(null);
  const { refresh } = useRestart();

  const enable = async (name) => {
    const { error } = await request('setPluginEnabled', { name, enabled: true });
    if (!error) setEnabled(name);
    refresh();
  };

  useEffect(() => {
    request('hardwareState').then(({ result }) => setState(result || null));
  }, []);

  const body = () => {
    if (state === undefined) return <CircularProgress />;
    if (!state?.device) {
      return (
        <Card>
          <CardContent>
            <Typography sx={{ marginBottom: 2 }}>{t('settings.hardware.no-device')}</Typography>
            {(state?.detected || []).map(({ name, model }) => (
              <Alert
                action={enabled !== name &&
                  <Button color="inherit" onClick={() => enable(name)} size="small">{t('settings.hardware.enable-device')}</Button>
                }
                key={name}
                severity={enabled === name ? 'success' : 'info'}
                sx={{ marginBottom: 2 }}
              >
                {enabled === name ? t('settings.hardware.device-enabled')
                  : t('settings.hardware.detected', { model, name: pluginName(t, name) })}
              </Alert>
            ))}
            <Button component={RouterLink} to="/settings/plugins" variant="outlined">
              {t('settings.sections.plugins.title')}
            </Button>
          </CardContent>
        </Card>
      );
    }
    const used = state.pins.filter((pin) => pin.used_by.length);
    const supply = state.pins.filter((pin) => !pin.used_by.length && isSupply(pin));
    const free = state.pins.filter((pin) => !pin.used_by.length && !isSupply(pin));
    const SEVERITY = { ok: 'success', todo: 'warning', info: 'info' };
    return (
      <>
        {(state.notes || []).map((note) => (
          <Alert key={`${note.id}:${note.text}`} severity={SEVERITY[note.level] || 'info'}>
            {note.text}
            {note.hint && <> ({t('setup-notice.hint')} <code>{note.hint}</code>)</>}
          </Alert>
        ))}
        <Card>
          <CardHeader subheader={state.device} title={state.model} />
          <Divider />
          <CardContent>
            <Stack spacing={1}>
              <Stack direction="row" spacing={1} sx={{ flexWrap: 'wrap', gap: 1 }}>
                {state.interfaces.filter(({ used_by: users }) => users.length).map((entry) => (
                  <Chip key={entry.id} label={`${entry.label}: ${usage(entry.used_by)}`} size="small" />
                ))}
              </Stack>
              <Button component={RouterLink} sx={{ alignSelf: 'flex-start' }}
                to={`/settings/plugins/device_${state.device}`} variant="outlined">
                {t('settings.hardware.device-settings')}
              </Button>
            </Stack>
          </CardContent>
        </Card>
        {state.boot_pending.length > 0 &&
          <CliHint commands={['lauschctl setup raspi', 'sudo reboot']} section="audio"
            text={t('settings.hardware.boot-pending', { changes: state.boot_pending.join(', ') })} />
        }
        {state.conflicts.length > 0 &&
          <Alert severity="error">{t('settings.hardware.conflicts', { pins: state.conflicts.join(', ') })}</Alert>
        }
        {state.unknown.length > 0 &&
          <Alert severity="warning">
            {t('settings.hardware.unknown', { pins: state.unknown.map((claim) => `${claim.resource} (${claim.owner})`).join(', ') })}
          </Alert>
        }
        <ButtonTest />
        <Card>
          <CardHeader title={t('settings.hardware.pins')} />
          <Divider />
          <CardContent>
            {used.length ? <PinTable pins={used} /> : <Typography>{t('settings.hardware.nothing-used')}</Typography>}
            <Button onClick={() => setShowAll(!showAll)} size="small" sx={{ marginTop: 1 }}>
              {showAll ? t('settings.hardware.hide-free') : t('settings.hardware.show-free', { count: free.length })}
            </Button>
            <Collapse in={showAll}><PinTable pins={free} /></Collapse>
          </CardContent>
        </Card>
        {supply.length > 0 &&
          <Card>
            <CardHeader subheader={t('settings.hardware.supply-help')} title={t('settings.hardware.supply')} />
            <Divider />
            <CardContent><PinTable pins={supply} /></CardContent>
          </Card>
        }
      </>
    );
  };

  return <SettingsPage title={t('settings.sections.hardware.title')}>{body()}</SettingsPage>;
};

export default HardwareSettings;
