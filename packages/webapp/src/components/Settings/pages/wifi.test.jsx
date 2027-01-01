import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, expect, test, vi } from 'vitest';

import request from '../../../api/request';
import WifiSettings from './wifi';

vi.mock('../../../api/request', async (original) => ({ ...await original(), default: vi.fn() }));
vi.mock('react-i18next', () => ({
  useTranslation: () => ({
    t: (key, options = {}) => [key, options.ssid, options.address, options.name].filter(Boolean).join(' '),
  }),
}));

const HOTSPOT = { configured: true, active: false, profile: 'hotspot', ssid: 'Phoniebox', address: '10.42.0.1', automatic: true };
const STATUS = {
  available: true, device: 'wlan0', enabled: true, connected: true, ssid: 'FRITZ!Box 7490', signal: 50,
  address: '192.168.0.82', hostname: 'lauschkiste', hotspot: HOTSPOT,
};
const NETWORKS = [
  { name: 'preconfigured', ssid: 'FRITZ!Box 7490', autoconnect: true, priority: 0, active: true, in_range: true, hotspot: false },
  { name: 'hotspot', ssid: 'Phoniebox', autoconnect: true, priority: -100, active: false, in_range: false, hotspot: true },
];

const answer = (status) => request.mockImplementation(async (command) => ({
  result: command === 'wifiStatus' ? status : command === 'wifiNetworks' ? NETWORKS : undefined,
}));

const show = () => render(<MemoryRouter><WifiSettings /></MemoryRouter>);

beforeEach(() => request.mockReset());

test('shows the connection, the hotspot and the saved networks without the hotspot among them', async () => {
  answer(STATUS);
  show();
  expect(await screen.findByText('settings.wifi.connected-to FRITZ!Box 7490')).toBeInTheDocument();
  expect(screen.getByText('Phoniebox')).toBeInTheDocument();
  expect(screen.getByText('settings.wifi.hotspot-off')).toBeInTheDocument();
  expect(screen.getByText('settings.wifi.hotspot-automatic')).toBeInTheDocument();
  expect(screen.getAllByRole('button', { name: 'settings.wifi.forget' })).toHaveLength(1);
});

test('names the connection by cable next to the WiFi', async () => {
  answer({ ...STATUS, cable: '192.168.0.99' });
  show();
  expect(await screen.findByText('settings.wifi.cable 192.168.0.99')).toBeInTheDocument();
  expect(screen.getByText('settings.wifi.connected-to FRITZ!Box 7490')).toBeInTheDocument();
});

test('tells how to reach the box while its hotspot is open', async () => {
  answer({ ...STATUS, connected: false, ssid: null, hotspot: { ...HOTSPOT, active: true } });
  show();
  expect(await screen.findByText('settings.wifi.on-hotspot')).toBeInTheDocument();
  expect(screen.getByText('settings.wifi.hotspot-open Phoniebox 10.42.0.1')).toBeInTheDocument();
});

test('explains what is missing when the plugin is off or there is no NetworkManager', async () => {
  request.mockResolvedValue({ result: undefined });
  const { unmount } = show();
  expect(await screen.findByText('settings.wifi.plugin-off')).toBeInTheDocument();
  unmount();
  answer({ available: false, enabled: false, connected: false, hotspot: { configured: false } });
  show();
  expect(await screen.findByText('settings.wifi.unavailable')).toBeInTheDocument();
});

test('connects with the name and password that were entered', async () => {
  answer(STATUS);
  show();
  await screen.findByText('settings.wifi.connected-to FRITZ!Box 7490');
  await userEvent.type(screen.getByLabelText('settings.wifi.ssid'), 'Bodensee');
  const connect = screen.getByRole('button', { name: 'settings.wifi.connect' });
  await userEvent.type(screen.getByLabelText('settings.wifi.password'), 'short');
  expect(connect).toBeDisabled();
  await userEvent.type(screen.getByLabelText('settings.wifi.password'), '12345');
  await userEvent.click(connect);
  expect(request).toHaveBeenCalledWith('wifiConnect', { ssid: 'Bodensee', password: 'short12345', hidden: false });
});

test('a refused password is named in the dialog, and the form keeps what was entered', async () => {
  answer(STATUS);
  show();
  await userEvent.type(await screen.findByLabelText('settings.wifi.ssid'), 'Bodensee');
  await userEvent.type(screen.getByLabelText('settings.wifi.password'), 'falsch1234');
  const others = request.getMockImplementation();
  request.mockImplementation(async (command) => (command === 'wifiConnect'
    ? { error: new Error('400: {"error":{"code":"wifi_password","message":"in English"}}') } : others(command)));
  await userEvent.click(screen.getByRole('button', { name: 'settings.wifi.connect' }));
  const dialog = within(await screen.findByRole('dialog'));
  expect(await dialog.findByText('settings.wifi.attempt-failed Bodensee')).toBeInTheDocument();
  expect(dialog.getByText('settings.wifi.wrong-password')).toBeInTheDocument();
  await userEvent.click(dialog.getByRole('button', { name: 'settings.wifi.dialog.back' }));
  await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
  expect(screen.getByLabelText('settings.wifi.ssid')).toHaveValue('Bodensee');
  expect(screen.getByLabelText('settings.wifi.password')).toHaveValue('falsch1234');
});

test('a page that is opened during or after a try shows how it goes', async () => {
  const onHotspot = { ...STATUS, connected: false, ssid: null, hotspot: { ...HOTSPOT, active: true } };
  answer({ ...onHotspot, attempt: { ssid: 'Bodensee', state: 'connecting' } });
  const { unmount } = show();
  expect(await screen.findByText('settings.wifi.dialog.connecting Bodensee')).toBeInTheDocument();
  unmount();
  answer({ ...onHotspot, attempt: { ssid: 'Bodensee', state: 'failed', code: 'wifi_password' } });
  show();
  expect(await screen.findByText('settings.wifi.attempt-failed Bodensee')).toBeInTheDocument();
  expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
});

test('saves a manually entered network for later without connecting', async () => {
  request.mockImplementation(async (command) => ({
    result: command === 'wifiStatus' ? STATUS : command === 'wifiNetworks' ? NETWORKS
      : command === 'wifiSave' ? [...NETWORKS, {
        name: 'Bodensee', ssid: 'Bodensee', autoconnect: true, priority: 0, active: false, in_range: false, hotspot: false,
      }] : undefined,
  }));
  show();
  await screen.findByText('settings.wifi.connected-to FRITZ!Box 7490');
  await userEvent.type(screen.getByLabelText('settings.wifi.ssid'), 'Bodensee');
  await userEvent.type(screen.getByLabelText('settings.wifi.password'), 'geheim1234');
  await userEvent.click(screen.getByRole('button', { name: 'settings.wifi.save-for-later' }));
  expect(request).toHaveBeenCalledWith('wifiSave', { ssid: 'Bodensee', password: 'geheim1234', hidden: false });
  expect(request).not.toHaveBeenCalledWith('wifiConnect', expect.anything());
  expect(await screen.findByText('settings.wifi.saved-for-later Bodensee')).toBeInTheDocument();
  expect(screen.getAllByRole('button', { name: 'settings.wifi.forget' })).toHaveLength(2);
});

test('asks twice before forgetting a network', async () => {
  answer(STATUS);
  show();
  await userEvent.click(await screen.findByRole('button', { name: 'settings.wifi.forget' }));
  expect(request).not.toHaveBeenCalledWith('wifiForget', expect.anything());
  expect(screen.getByText('settings.wifi.forget-active Phoniebox')).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'settings.wifi.forget-confirm' }));
  expect(request).toHaveBeenCalledWith('wifiForget', { name: 'preconfigured' });
});

test.each([
  ['a hotspot', {}, 'settings.wifi.forget-active Phoniebox', 'settings.wifi.forgotten-hotspot Phoniebox 10.42.0.1 preconfigured'],
  ['no hotspot', { hotspot: { ...HOTSPOT, configured: false } }, 'settings.wifi.forget-active-no-hotspot Phoniebox', 'settings.wifi.forgotten preconfigured'],
  ['a faulty hotspot', { hotspot_faulty: true }, 'settings.wifi.forget-active-no-hotspot Phoniebox', 'settings.wifi.forgotten preconfigured'],
  ['a cable', { cable: '192.168.0.99' }, null, 'settings.wifi.forgotten preconfigured'],
])('forgetting the network in use with %s', async (_, status, warning, text) => {
  request.mockImplementation(async (command) => ({
    result: { wifiStatus: { ...STATUS, ...status }, wifiNetworks: NETWORKS, wifiForget: NETWORKS.slice(1) }[command],
  }));
  show();
  await userEvent.click(await screen.findByRole('button', { name: 'settings.wifi.forget' }));
  if (warning) expect(screen.getByText(warning)).toBeInTheDocument();
  else expect(screen.queryByText(/forget-active/)).not.toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'settings.wifi.forget-confirm' }));
  expect(await screen.findByText(text)).toBeInTheDocument();
});

test('a hotspot nobody can log in to is named', async () => {
  answer({ ...STATUS, hotspot_faulty: true });
  show();
  expect(await screen.findByText('settings.wifi.hotspot-faulty')).toBeInTheDocument();
});

test('on the hotspot it warns that joining can interrupt it', async () => {
  answer({ ...STATUS, connected: false, ssid: null, hotspot: { ...HOTSPOT, active: true } });
  show();
  expect(await screen.findByText('settings.wifi.hotspot-switch-warning')).toBeInTheDocument();
});
