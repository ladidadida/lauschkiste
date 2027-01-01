import { act, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';

import { continueAt, pageHost, reachable } from '../../../utils/box-address';
import request from '../../../api/request';
import WifiConnectDialog from './wifi-connect-dialog';

vi.mock('../../../api/request', async (original) => ({ ...await original(), default: vi.fn() }));
vi.mock('../../../utils/box-address', () => ({
  addressOf: (host) => `http://${host}`, continueAt: vi.fn(), pageHost: vi.fn(), reachable: vi.fn(),
}));
vi.mock('react-i18next', () => ({
  useTranslation: () => ({
    t: (key, options = {}) => [key, options.ssid, options.address, options.count].filter((v) => v !== undefined).join(' '),
  }),
}));

const ONLINE = { hostname: 'lauschkiste', address: null, hotspot: { active: true, ssid: 'Box', address: '10.0.0.1' } };
const CONNECTING = { ...ONLINE, attempt: { ssid: 'Bodensee', state: 'connecting' } };
const JOINED = { ...CONNECTING, leaving: { ssid: 'Bodensee', address: '192.168.0.82' } };
const CONFIRM = { ...CONNECTING, leaving: { ssid: 'Bodensee', address: null } };
const CONNECTED = { ...ONLINE, address: '192.168.0.82', attempt: { ssid: 'Bodensee', state: 'connected' } };
const AWAY = null;
const NETWORK = { ssid: 'Bodensee', password: 'geheim1234', hidden: false };

let box;
let found;
const onClose = vi.fn();
const later = (seconds) => act(() => vi.advanceTimersByTimeAsync(seconds * 1000));
const open = async () => {
  render(<WifiConnectDialog network={NETWORK} onClose={onClose} status={ONLINE} />);
  await later(0);
};

beforeEach(() => {
  vi.useFakeTimers();
  vi.clearAllMocks();
  box = CONNECTING;
  found = [];
  pageHost.mockReturnValue('10.0.0.1');
  reachable.mockImplementation(async (host) => found.includes(host));
  request.mockImplementation(async () => (box ? { result: box } : { error: new Error('Failed to fetch') }));
});
afterEach(() => vi.useRealTimers());

const left = () => request.mock.calls.filter(([command]) => command === 'wifiLeaveHotspot').map(([, args]) => args.leave);

test('the hotspot stays open until this device is in the new network, then the page is loaded from there', async () => {
  await open();
  expect(screen.getByText('settings.wifi.dialog.connecting Bodensee')).toBeInTheDocument();
  expect(request.mock.calls.filter(([command]) => command === 'wifiConnect')).toEqual([['wifiConnect', NETWORK]]);
  box = JOINED;
  found = ['192.168.0.82', '10.0.0.1'];  // the new address answers through the hotspot, too
  await later(300);
  expect(screen.getByRole('link', { name: 'http://192.168.0.82' })).toBeInTheDocument();
  expect(screen.getByText('settings.wifi.dialog.change-now Bodensee')).toBeInTheDocument();
  box = AWAY;  // one lost answer does not count
  await later(4);
  expect(continueAt).not.toHaveBeenCalled();
  found = [];
  await later(30);
  expect(screen.getByText(/settings.wifi.dialog.not-found Bodensee.*still-open/)).toBeInTheDocument();
  found = ['192.168.0.82'];
  await later(2);
  expect(screen.getByText('settings.wifi.dialog.found')).toBeInTheDocument();
  expect(continueAt).not.toHaveBeenCalled();
  await later(3);
  expect(continueAt).toHaveBeenCalledExactlyOnceWith('192.168.0.82');
  expect(screen.getByRole('dialog')).toBeInTheDocument();
  expect(left()).toEqual([]);
});

test('back on the hotspot the page waits again', async () => {
  box = JOINED;
  await open();
  box = AWAY;
  await later(3);
  expect(screen.getByText('settings.wifi.dialog.searching Bodensee')).toBeInTheDocument();
  box = JOINED;
  await later(3);
  expect(screen.getByText('settings.wifi.dialog.change-now Bodensee')).toBeInTheDocument();
});

test('the page from the new address closes the hotspot and then the dialog', async () => {
  pageHost.mockReturnValue('192.168.0.82');
  box = JOINED;
  render(<WifiConnectDialog onClose={onClose} status={JOINED} />);
  await later(1);
  expect(screen.getByText('settings.wifi.dialog.closing')).toBeInTheDocument();
  box = AWAY;
  await later(5);
  expect(screen.getByText('settings.wifi.dialog.closing')).toBeInTheDocument();
  box = CONNECTED;
  await later(3);
  expect(left()).toEqual([true]);
  expect(onClose).toHaveBeenCalledExactlyOnceWith(true);
});

test('the new address opened through the hotspot does not close it', async () => {
  pageHost.mockReturnValue('192.168.0.82');
  found = ['10.0.0.1'];
  box = JOINED;
  render(<WifiConnectDialog onClose={onClose} status={JOINED} />);
  await later(10);
  expect(screen.getByText('settings.wifi.dialog.change-now Bodensee')).toBeInTheDocument();
  expect(left()).toEqual([]);
});

test('the hotspot can be closed by hand', async () => {
  box = JOINED;
  await open();
  fireEvent.click(screen.getByRole('button', { name: 'settings.wifi.dialog.close-hotspot' }));
  await later(2);
  expect(left()).toEqual([true]);
  box = AWAY;
  await later(3);
  expect(screen.getByText('settings.wifi.dialog.searching Bodensee')).toBeInTheDocument();
  found = ['lauschkiste.local'];
  await later(6);
  expect(continueAt).toHaveBeenCalledExactlyOnceWith('lauschkiste.local');
});

test('a box that cannot do both says so and waits for the word', async () => {
  box = CONFIRM;
  await open();
  await later(60);
  expect(screen.getByText('settings.wifi.dialog.confirm Bodensee')).toBeInTheDocument();
  expect(screen.getByText('settings.wifi.dialog.afterwards Bodensee lauschkiste.local')).toBeInTheDocument();
  expect(left()).toEqual([]);
  fireEvent.click(screen.getByRole('button', { name: 'settings.wifi.dialog.close-and-connect' }));
  await later(2);
  box = AWAY;
  found = ['lauschkiste.local'];
  await later(6);
  expect(left()).toEqual([true]);
  expect(continueAt).toHaveBeenCalledWith('lauschkiste.local');
});

test('instead of closing the hotspot the network can be given up', async () => {
  box = CONFIRM;
  await open();
  fireEvent.click(screen.getByRole('button', { name: 'general.buttons.cancel' }));
  await later(3);
  expect(onClose).not.toHaveBeenCalled();
  box = ONLINE;
  await later(3);
  expect(left()).toEqual([false]);
  expect(onClose).toHaveBeenCalledExactlyOnceWith(false);
});

test('a short break of the hotspot is explained, and a wrong password shown when it is back', async () => {
  await open();
  box = AWAY;
  await later(3);
  expect(screen.getByText('settings.wifi.dialog.hotspot-away Box')).toBeInTheDocument();
  box = { ...ONLINE, attempt: { ssid: 'Bodensee', state: 'failed', code: 'wifi_password' } };
  await later(3);
  expect(screen.getByText('settings.wifi.wrong-password')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'settings.wifi.dialog.back' }));
  expect(onClose).toHaveBeenCalledWith(false);
});

test('when this device changed networks with the box, it finds it by its name', async () => {
  await open();
  box = AWAY;
  found = ['lauschkiste.local'];
  await later(6);
  expect(continueAt).toHaveBeenCalledWith('lauschkiste.local');
});

test('where the page stays reachable it ends with the address', async () => {
  pageHost.mockReturnValue('192.168.0.99');
  await open();
  box = CONNECTED;
  await later(3);
  expect(screen.getByText('settings.wifi.connected-to Bodensee')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'settings.wifi.dialog.finish' }));
  expect(onClose).toHaveBeenCalledWith(true);
  expect(continueAt).not.toHaveBeenCalled();
});

test('the result of the try before is not taken for this one', async () => {
  let taken;
  box = { ...ONLINE, attempt: { ssid: 'Bodensee', state: 'failed', code: 'wifi_password' } };
  const status = request.getMockImplementation();
  request.mockImplementation((command) => (command === 'wifiConnect'
    ? new Promise((resolve) => { taken = resolve; }) : status()));
  await open();
  await later(5);
  expect(screen.queryByText('settings.wifi.wrong-password')).not.toBeInTheDocument();
  box = JOINED;
  taken({ result: CONNECTING });
  await later(0);
  expect(screen.getByText('settings.wifi.dialog.change-now Bodensee')).toBeInTheDocument();
});
