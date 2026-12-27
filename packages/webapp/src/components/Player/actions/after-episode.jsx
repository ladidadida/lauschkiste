import { useContext, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';

import { IconButton, Menu, MenuItem } from '@mui/material';
import QueuePlayNextIcon from '@mui/icons-material/QueuePlayNext';

import PubSubContext from '../../../context/pubsub/context';
import { PODCASTS_TOPIC } from '../../../config';
import request from '../../../utils/request';

const CHOICES = ['stop', 'newer', 'older'];

// What plays when an episode of the podcast has ended.
const AfterEpisode = ({ podcast }) => {
  const { t } = useTranslation();
  const { state: { [PODCASTS_TOPIC]: changed } = {} } = useContext(PubSubContext);
  const [anchor, setAnchor] = useState(null);
  const [podcasts, setPodcasts] = useState([]);

  useEffect(() => {
    if (changed?.podcasts) setPodcasts(changed.podcasts);
    else request('podcastsList').then(({ result }) => setPodcasts(result || []));
  }, [changed]);

  const current = podcasts.find(({ id }) => id === podcast)?.after_episode || 'stop';

  const choose = async (value) => {
    setAnchor(null);
    const { error } = await request('podcastSetAfterEpisode', { podcast, after_episode: value });
    if (error) return;
    setPodcasts((list) => list.map((entry) => (
      entry.id === podcast ? { ...entry, after_episode: value } : entry
    )));
  };

  return (
    <>
      <IconButton
        aria-label={t('player.after-episode.title')}
        color={current === 'stop' ? 'default' : 'primary'}
        onClick={(event) => setAnchor(event.currentTarget)}
        title={t('player.after-episode.title')}
      >
        <QueuePlayNextIcon />
      </IconButton>
      <Menu anchorEl={anchor} onClose={() => setAnchor(null)} open={Boolean(anchor)}>
        {CHOICES.map((value) => (
          <MenuItem key={value} onClick={() => choose(value)} selected={value === current}>
            {t(`player.after-episode.${value}`)}
          </MenuItem>
        ))}
      </Menu>
    </>
  );
};

export default AfterEpisode;
