import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';

import ItemSelect from '../../item-select';
import request from '../../../../../utils/request';
import { AFTER_EPISODE } from '../../../../../config';

const SelectPodcasts = ({
  actionData,
  handleActionDataChange,
}) => {
  const { t } = useTranslation();
  const [podcasts, setPodcasts] = useState([]);
  const [episodes, setEpisodes] = useState([]);
  const { podcast, episode, after_episode: afterEpisode } = actionData.command?.args || {};

  useEffect(() => {
    request('podcastsList').then(({ result }) => setPodcasts(result || []));
  }, []);

  useEffect(() => {
    setEpisodes([]);
    if (podcast) {
      request('podcastEpisodes', { podcast }).then(({ result }) => setEpisodes(result || []));
    }
  }, [podcast]);

  const change = (args) => handleActionDataChange('podcasts', 'podcast_play', args);

  return (
    <>
      <ItemSelect
        label={t('cards.controls.actions.podcasts.podcast')}
        onChange={(value) => change({ podcast: value, after_episode: afterEpisode || 'stop' })}
        options={podcasts.map(({ id, name }) => ({ value: id, label: name }))}
        placeholder={podcasts.length ? undefined : t('cards.controls.actions.podcasts.none')}
        value={podcast}
      />
      {podcast &&
        <ItemSelect
          emptyLabel={t(`cards.controls.actions.podcasts.${afterEpisode === 'newer' ? 'oldest' : 'newest'}-unheard`)}
          label={t('cards.controls.actions.podcasts.episode')}
          onChange={(value) => change({ podcast, episode: value, after_episode: afterEpisode })}
          options={episodes.map(({ id, title }) => ({ value: id, label: title }))}
          value={episode}
        />
      }
      {podcast &&
        <ItemSelect
          emptyLabel={afterEpisode ? undefined : t('cards.controls.actions.podcasts.after-episode-player')}
          label={t('cards.controls.actions.podcasts.after-episode')}
          onChange={(value) => change({ podcast, episode, after_episode: value })}
          options={AFTER_EPISODE.map((value) => ({ value, label: t(`player.after-episode.${value}`) }))}
          value={afterEpisode}
        />
      }
    </>
  );
};

export default SelectPodcasts;
