import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test, vi } from 'vitest';

import PubSubContext from '../../context/pubsub/context';
import PlayerContext from '../../context/player/context';
import { PHONE_AUDIO_TOPIC, PLAYER_STATUS_TOPIC } from '../../config';
import request from '../../utils/request';
import PhoneSource from '../Player/actions/phone-source';
import PhoneNotice from '../Player/phone-notice';
import PhoneAudioSettings from '../Settings/pages/phone-audio';

vi.mock('../../utils/request', () => ({ default: vi.fn(), requestErrorMessage: () => 'failed' }));
vi.mock('react-i18next', () => ({
  useTranslation: () => ({ t: (key, options = {}) => [key, options.name].filter(Boolean).join(' ') }),
}));
vi.mock('../Settings/cli-hint', () => ({ default: ({ commands }) => <code>{commands[0]}</code> }));

const MUM = { id: 'AA:01', name: 'Mum', connected: true, connecting: false, playing: true };
const DAD = { id: 'AA:02', name: 'Dad', connected: false, connecting: false, playing: false };
const STATUS = { available: true, choice: 'auto', phones: [MUM, DAD], unreachable: null, pairing_seconds: null };

const show = (element, published) => (
  <PubSubContext.Provider value={{ state: published ? { [PHONE_AUDIO_TOPIC]: published } : {} }}>
    {element}
  </PubSubContext.Provider>
);

const answer = (status) => request.mockImplementation(async () => ({ result: status }));

test('the player offers the choice of the phone', async () => {
  answer(STATUS);
  const { rerender } = render(show(<PhoneSource />));
  await userEvent.click(await screen.findByRole('button', { name: 'phone-audio.title' }));
  expect(screen.getByRole('radio', { name: 'phone-audio.auto' })).toBeChecked();
  expect(screen.getByRole('radio', { name: /^Mum.*playing/ })).not.toBeChecked();

  await userEvent.click(screen.getByRole('radio', { name: /^Dad.*away/ }));
  expect(request).toHaveBeenCalledWith('phoneAudioSelect', { phone: 'AA:02' });

  rerender(show(<PhoneSource />, { ...STATUS, phones: [MUM, { ...DAD, connecting: true }] }));
  expect(screen.getByRole('radio', { name: /^Dad.*connecting/ })).toBeChecked();
  rerender(show(<PhoneSource />, { ...STATUS, unreachable: 'AA:02' }));
  expect(screen.getByText('phone-audio.unreachable Dad')).toBeInTheDocument();
  expect(screen.getByRole('radio', { name: 'phone-audio.auto' })).toBeChecked();
});

test('pairing shows its countdown and can be ended', async () => {
  answer({ ...STATUS, phones: [] });
  const { rerender } = render(show(<PhoneAudioSettings />));
  await userEvent.click(await screen.findByRole('button', { name: 'phone-audio.pair' }));
  expect(request).toHaveBeenCalledWith('phoneAudioPair', undefined);

  rerender(show(<PhoneAudioSettings />, { ...STATUS, pairing_seconds: 120 }));
  expect(screen.getByText(/phone-audio.pairing/)).toHaveTextContent('2:00');
  await userEvent.click(screen.getByRole('button', { name: 'general.buttons.cancel' }));
  expect(request).toHaveBeenCalledWith('phoneAudioStopPairing', undefined);
});

test('a phone is renamed and removed in the settings', async () => {
  answer(STATUS);
  render(show(<PhoneAudioSettings />));
  await userEvent.click(await screen.findByRole('button', { name: 'phone-audio.edit Dad' }));
  await userEvent.clear(screen.getByRole('textbox'));
  await userEvent.type(screen.getByRole('textbox'), 'Papa');
  await userEvent.click(screen.getByRole('button', { name: 'general.buttons.save' }));
  expect(request).toHaveBeenCalledWith('phoneAudioRename', { phone: 'AA:02', name: 'Papa' });

  await userEvent.click(screen.getByRole('button', { name: 'phone-audio.edit Mum' }));
  await userEvent.click(screen.getByRole('button', { name: 'phone-audio.forget' }));
  expect(request).toHaveBeenCalledWith('phoneAudioForget', { phone: 'AA:01' });
});

test('without the plugin the player shows nothing and the settings say how to set it up', async () => {
  request.mockResolvedValue({ error: new Error('404') });
  render(show(<><PhoneSource /><PhoneAudioSettings /></>));
  expect(await screen.findByText('lauschctl setup bluetooth')).toBeInTheDocument();
  expect(screen.queryByRole('button')).not.toBeInTheDocument();
});

test('a connected phone waits while the box plays, a button switches to it', async () => {
  answer(STATUS);
  const notice = (playerstatus) => (
    <PlayerContext.Provider value={{ state: { [PLAYER_STATUS_TOPIC]: playerstatus } }}>
      {show(<PhoneNotice />)}
    </PlayerContext.Provider>
  );
  const { rerender } = render(notice({ provider: 'local_audio', state: 'play' }));
  await userEvent.click(await screen.findByRole('button', { name: 'phone-audio.switch' }));
  expect(screen.getByText('phone-audio.waiting Mum')).toBeInTheDocument();
  expect(request).toHaveBeenCalledWith('phoneAudioPlay', undefined);

  rerender(notice({ provider: 'local_audio', state: 'pause' }));
  expect(screen.queryByRole('button')).not.toBeInTheDocument();
  rerender(notice({ provider: 'phone', state: 'play' }));
  expect(screen.queryByRole('button')).not.toBeInTheDocument();
});
