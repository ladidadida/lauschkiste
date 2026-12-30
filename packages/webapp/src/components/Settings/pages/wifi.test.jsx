import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, expect, test, vi } from 'vitest';

import request from '../../../api/request';
import WifiSettings from './wifi';

vi.mock('../../../api/request', () => ({ default: vi.fn(), requestErrorMessage: (error) => error?.message || null }));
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
  expect(screen.getByText('settings.wifi.forget-active')).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'settings.wifi.forget-confirm' }));
  expect(request).toHaveBeenCalledWith('wifiForget', { name: 'preconfigured' });
});

test('on the hotspot it warns that joining closes it and says where the box will be', async () => {
  answer({ ...STATUS, connected: false, ssid: null, hostname: 'lauschkiste', hotspot: { ...HOTSPOT, active: true } });
  show();
  expect(await screen.findByText('settings.wifi.hotspot-switch-warning')).toBeInTheDocument();
  request.mockImplementation(async (command) => ({
    result: command === 'wifiConnect'
      ? { ...STATUS, connected: false, hostname: 'lauschkiste', hotspot: { ...HOTSPOT, active: true },
        attempt: { ssid: 'Bodensee', state: 'connecting' } }
      : command === 'wifiStatus' ? STATUS : NETWORKS,
  }));
  await userEvent.type(screen.getByLabelText('settings.wifi.ssid'), 'Bodensee');
  await userEvent.click(screen.getByRole('button', { name: 'settings.wifi.connect' }));
  expect(await screen.findAllByText('settings.wifi.switching Bodensee lauschkiste.local')).not.toHaveLength(0);
});

test('shows why joining failed once the hotspot is back', async () => {
  answer({ ...STATUS, connected: false, hotspot: { ...HOTSPOT, active: true },
    attempt: { ssid: 'Bodensee', state: 'failed', message: 'Secrets were required' } });
  show();
  expect(await screen.findByText('settings.wifi.attempt-failed Bodensee')).toBeInTheDocument();
  expect(screen.getByText('Secrets were required')).toBeInTheDocument();
});

test('a failing status request while switching does not turn the page into "plugin off"', async () => {
  answer({ ...STATUS, attempt: { ssid: 'Bodensee', state: 'connecting' } });
  show();
  await screen.findByText('settings.wifi.switching Bodensee lauschkiste.local');
  request.mockResolvedValue({ error: { message: 'network' } });
  await new Promise((resolve) => setTimeout(resolve, 3200));
  expect(screen.queryByText('settings.wifi.plugin-off')).not.toBeInTheDocument();
});
