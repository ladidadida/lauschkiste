import { useState } from 'react';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test, vi } from 'vitest';

import request from '../../../../../utils/request';
import { buildActionData, buildCardEntry } from '../../../utils';
import SelectPodcasts from './index';

vi.mock('../../../../../utils/request', () => ({ default: vi.fn() }));
vi.mock('react-i18next', () => ({ useTranslation: () => ({ t: (key) => key }) }));

const P = 'cards.controls.actions.podcasts';
let entry;

const Form = ({ args }) => {
  const [actionData, setActionData] = useState(buildActionData('podcasts', 'podcast_play', args));
  entry = buildCardEntry(actionData);
  return (
    <SelectPodcasts
      actionData={actionData}
      handleActionDataChange={(...data) => setActionData(buildActionData(...data))}
    />
  );
};

test('a card stores the podcast, what plays after an episode and optionally the episode', async () => {
  request.mockImplementation(async (command) => ({
    result: command === 'podcastsList' ? [{ id: 'maus', name: 'Maus' }] : [{ id: 'e1', title: 'Folge 1' }],
  }));
  render(<Form args={{}} />);
  await screen.findByRole('option', { name: 'Maus' });
  await userEvent.selectOptions(screen.getByLabelText(`${P}.podcast`), 'maus');
  expect(entry).toEqual({ action: 'podcasts.play', args: { podcast: 'maus', after_episode: 'stop' } });

  await userEvent.selectOptions(screen.getByLabelText(`${P}.after-episode`), 'newer');
  expect(screen.getByRole('option', { name: `${P}.oldest-unheard` })).toBeInTheDocument();
  await screen.findByRole('option', { name: 'Folge 1' });
  await userEvent.selectOptions(screen.getByLabelText(`${P}.episode`), 'e1');
  expect(entry.args).toEqual({ podcast: 'maus', episode: 'e1', after_episode: 'newer' });
});

test('a card without the setting keeps following the player', async () => {
  request.mockResolvedValue({ result: [] });
  render(<Form args={{ podcast: 'maus' }} />);
  expect(await screen.findByRole('option', { name: `${P}.after-episode-player` })).toBeInTheDocument();
  expect(entry.args).toEqual({ podcast: 'maus' });
});
