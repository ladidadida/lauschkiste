import { useCallback, useEffect, useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';

import {
  Alert,
  Button,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Link,
  Stack,
  Typography,
} from '@mui/material';

import { addressOf, continueAt, pageHost, reachable } from '../../../utils/box-address';
import request, { requestErrorCode, requestErrorMessage } from '../../../api/request';

const PAUSE_MS = 1500;
const ANSWER_MS = 6000;
// Without the box for this long, the dialog says what to check; it goes on looking
const HINT_MS = 25000;
// Time to read that it worked before the page is loaded anew
const FOUND_MS = 2500;

const sleep = (ms) => new Promise((resolve) => { setTimeout(resolve, ms); });

const currentStatus = async () => {
  const answer = await Promise.race([request('wifiStatus'), sleep(ANSWER_MS)]);
  return answer?.result || null;
};

// Joins a network and stays until the page can go on. All of it runs here in the browser: the box can be out of reach
// while it changes networks, and this device has to change, too. Without `network` it follows a try that runs.
//
// connecting
//   joined     the box is in the network and its hotspot still open: this device can change networks now
//     searching  this device has left the hotspot, or the hotspot was closed from here
//     found      the box answers in the new network: the page is loaded from there
//     closing    (the page loaded from there) the hotspot is not needed any more
//   confirm    the box has to close its hotspot before it can join
//     switching  it does, and can only be looked for
//   done, failed, and the ends without a last word: moved, cancelled
const WifiConnectDialog = ({ network, status: initial, onClose }) => {
  const { t } = useTranslation();
  const ssid = network?.ssid || initial.attempt?.ssid || '';
  const hotspot = initial.hotspot || {};
  const boxName = initial.hostname ? `${initial.hostname}.local` : null;

  const [phase, setPhase] = useState('connecting');
  const [error, setError] = useState(null);
  const [address, setAddress] = useState(null);
  const [lost, setLost] = useState(false);
  const [stuck, setStuck] = useState(false);
  const [named, setNamed] = useState(null);
  const [left, setLeft] = useState(false);
  // What the box was told about its hotspot: null, 'leave' or 'stay'
  const told = useRef(null);
  const started = useRef(false);
  // Before the box has taken the order, its status is about the try before
  const [ordered, setOrdered] = useState(!network);

  useEffect(() => {
    if (!network || started.current) return;
    started.current = true;
    request('wifiConnect', network).then(({ error: failure }) => {
      const code = failure && requestErrorCode(failure);
      // Without an answer from the box its status tells how it went
      if (!code) {
        setOrdered(true);
        return;
      }
      setError({ code, message: requestErrorMessage(failure) });
      setPhase('failed');
    });
  }, [network]);

  const leaveHotspot = useCallback(async (leave) => {
    told.current = leave ? 'leave' : 'stay';
    setLeft(leave);
    const { error: failure } = await request('wifiLeaveHotspot', { leave });
    if (failure) {
      told.current = null;
      setLeft(false);
    }
  }, []);

  const over = ['done', 'failed', 'moved', 'cancelled'].includes(phase);
  useEffect(() => {
    if (over || !ordered) return undefined;
    let active = true;
    let known = null;
    let moved = false;
    let missingSince = null;

    const follow = async () => {
      while (active) {
        const status = await currentStatus();
        if (!active) return;
        setLost(!status);
        if (status) {
          missingSince = null;
          setStuck(false);
          const { attempt, leaving } = status;
          if (told.current === 'stay' && attempt?.state !== 'connecting') {
            setPhase('cancelled');
            return;
          }
          if (leaving && !told.current) {
            known = leaving.address;
            setAddress(known);
            // The new address answers through the hotspot, too: only without that is this device in the new network
            if (known && pageHost() === known && !await reachable(status.hotspot.address)) {
              if (!active) return;
              moved = true;
              setPhase('closing');
              leaveHotspot(true);
            }
            else if (active && !told.current) setPhase(known ? 'joined' : 'confirm');
          }
          else if (attempt?.ssid === ssid && attempt.state === 'failed') {
            setError(attempt);
            setPhase('failed');
            return;
          }
          else if (attempt?.ssid === ssid && attempt.state === 'connected') {
            setAddress(status.address);
            setPhase(moved ? 'moved' : 'done');
            return;
          }
        }
        else {
          missingSince ??= Date.now();
          if (known && !moved) setPhase('searching');
          if (Date.now() - missingSince > HINT_MS) setStuck(true);
          for (const host of known && !told.current ? [known] : [known, boxName]) {
            if (host && host !== pageHost() && await reachable(host) && !await reachable(pageHost())) {
              if (!active) return;
              setPhase('found');
              await sleep(FOUND_MS);
              if (active) continueAt(host);
              active = false;
              return;
            }
          }
        }
        await sleep(PAUSE_MS);
      }
    };
    follow();
    return () => { active = false; };
  }, [over, ordered, ssid, boxName, leaveHotspot]);

  useEffect(() => {
    if (phase === 'moved' || phase === 'cancelled') onClose(phase === 'moved');
  }, [phase, onClose]);

  useEffect(() => {
    if (!address || !boxName) return undefined;
    let active = true;
    reachable(boxName).then((found) => { if (active) setNamed(found); });
    return () => { active = false; };
  }, [address, boxName]);

  const closeHotspot = () => {
    setPhase(address ? 'searching' : 'switching');
    leaveHotspot(true);
  };

  const title = {
    connecting: 'settings.wifi.dialog.connecting',
    confirm: 'settings.wifi.dialog.confirm-title',
    switching: 'settings.wifi.dialog.connecting',
    found: 'settings.wifi.dialog.found-title',
    failed: 'settings.wifi.attempt-failed',
  }[phase] || 'settings.wifi.connected-to';

  const addressLink = address && <Link href={addressOf(address)}>{addressOf(address)}</Link>;

  const addresses = () => address && (
    <div>
      <Typography variant="body2">{t('settings.wifi.dialog.address')}{' '}{addressLink}</Typography>
      {named !== null && (
        <Typography color="text.secondary" variant="body2">
          {t(named ? 'settings.wifi.dialog.name-works' : 'settings.wifi.dialog.name-unknown', { address: boxName })}
        </Typography>
      )}
    </div>
  );

  const waiting = (text) => (
    <Stack direction="row" spacing={2} sx={{ alignItems: 'center' }}>
      <CircularProgress size={28} sx={{ flexShrink: 0 }} />
      <Typography aria-live="polite" variant="body2">{text}</Typography>
    </Stack>
  );

  const afterwards = (
    <>
      <Typography variant="body2">{t('settings.wifi.dialog.afterwards', { ssid, address: boxName })}</Typography>
      <Typography variant="body2">{t('settings.wifi.dialog.afterwards-failed', { hotspot: hotspot.ssid })}</Typography>
    </>
  );

  const content = {
    connecting: () => (
      <>
        {waiting(t('settings.wifi.dialog.please-wait'))}
        {lost && !stuck && hotspot.active &&
          <Typography variant="body2">{t('settings.wifi.dialog.hotspot-away', { ssid: hotspot.ssid })}</Typography>}
        {stuck && (
          <Alert severity="warning">
            {t(hotspot.active ? 'settings.wifi.dialog.lost-hotspot' : 'settings.wifi.dialog.lost', { ssid, hotspot: hotspot.ssid, address: boxName })}
          </Alert>
        )}
      </>
    ),
    joined: () => (
      <>
        {addresses()}
        <Typography variant="body2">{t('settings.wifi.dialog.change-now', { ssid })}</Typography>
        <Typography color="text.secondary" variant="body2">{t('settings.wifi.dialog.or-close', { hotspot: hotspot.ssid })}</Typography>
      </>
    ),
    searching: () => (
      <>
        {addresses()}
        {waiting(t('settings.wifi.dialog.searching', { ssid }))}
        {stuck && (
          <Alert severity="warning">
            {t('settings.wifi.dialog.not-found', { ssid })}
            {!left && ` ${t('settings.wifi.dialog.still-open', { hotspot: hotspot.ssid })}`}
          </Alert>
        )}
      </>
    ),
    found: () => waiting(t('settings.wifi.dialog.found')),
    closing: () => waiting(t('settings.wifi.dialog.closing')),
    confirm: () => (
      <>
        <Alert severity="warning">{t('settings.wifi.dialog.confirm', { ssid })}</Alert>
        {afterwards}
      </>
    ),
    switching: () => (
      <>
        {waiting(t('settings.wifi.dialog.switching', { ssid }))}
        {afterwards}
        {stuck && <Alert severity="warning">{t('settings.wifi.dialog.not-found', { ssid })}</Alert>}
      </>
    ),
    done: addresses,
    failed: () => (
      <>
        <Typography variant="body2">
          {t(error?.code === 'wifi_password' ? 'settings.wifi.wrong-password' : 'settings.wifi.attempt-help')}
        </Typography>
        {error?.code !== 'wifi_password' && error?.message &&
          <Typography color="text.secondary" variant="caption">{error.message}</Typography>}
      </>
    ),
  }[phase] || (() => null);

  return (
    <Dialog
      fullWidth
      maxWidth="xs"
      open
      slotProps={{ backdrop: { sx: { backdropFilter: 'blur(6px)', backgroundColor: 'rgba(0, 0, 0, 0.6)' } } }}
    >
      <DialogTitle>{t(title, { ssid })}</DialogTitle>
      <DialogContent><Stack spacing={2}>{content()}</Stack></DialogContent>
      <DialogActions sx={{ flexWrap: 'wrap' }}>
        {phase === 'joined' && <Button onClick={closeHotspot} variant="outlined">{t('settings.wifi.dialog.close-hotspot')}</Button>}
        {phase === 'confirm' && (
          <>
            <Button onClick={() => { setPhase('connecting'); leaveHotspot(false); }}>{t('general.buttons.cancel')}</Button>
            <Button onClick={closeHotspot} variant="contained">{t('settings.wifi.dialog.close-and-connect')}</Button>
          </>
        )}
        {stuck && !over && <Button onClick={() => onClose(false)}>{t('settings.wifi.dialog.close')}</Button>}
        {phase === 'failed' && <Button onClick={() => onClose(false)} variant="contained">{t('settings.wifi.dialog.back')}</Button>}
        {phase === 'done' && <Button onClick={() => onClose(true)} variant="contained">{t('settings.wifi.dialog.finish')}</Button>}
      </DialogActions>
    </Dialog>
  );
};

export default WifiConnectDialog;
