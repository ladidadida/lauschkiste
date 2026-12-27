import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test, vi } from 'vitest';

import PubSubContext from '../../../context/pubsub/context';
import request from '../../../utils/request';
import AfterEpisode from './after-episode';
import useAfterEpisode from './use-after-episode';

vi.mock('../../../utils/request', () => ({ default: vi.fn() }));
vi.mock('react-i18next', () => ({ useTranslation: () => ({ t: (key) => key }) }));

const Podcast = ({ id }) => {
  const [value, change] = useAfterEpisode(id);
  return <AfterEpisode onChange={change} value={value} />;
};

test('shows and sets what plays after an episode of the podcast', async () => {
  request.mockImplementation(async (command) => (command === 'podcastsList' ? {
    result: [{ id: 'other', after_episode: 'older' }, { id: 'maus', after_episode: 'newer' }],
  } : { result: null }));
  render(<PubSubContext.Provider value={{ state: {} }}><Podcast id="maus" /></PubSubContext.Provider>);
  const open = () => userEvent.click(screen.getByRole('button', { name: 'player.after-episode.title' }));
  const option = (value) => screen.findByRole('menuitem', { name: `player.after-episode.${value}` });

  await open();
  expect(await option('newer')).toHaveClass('Mui-selected');
  await userEvent.click(await option('older'));
  expect(request).toHaveBeenCalledWith('podcastSetAfterEpisode', { podcast: 'maus', after_episode: 'older' });
  await open();
  expect(await option('older')).toHaveClass('Mui-selected');
});
