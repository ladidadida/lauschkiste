import { useContext, useEffect, useState } from 'react';

import PubSubContext from '../../../context/pubsub/context';
import { PODCASTS_TOPIC } from '../../../config';
import request from '../../../utils/request';

// What plays when an episode of `podcast` (an id, or undefined) has ended, and a function to change it.
const useAfterEpisode = (podcast) => {
  const { state: { [PODCASTS_TOPIC]: changed } = {} } = useContext(PubSubContext);
  const [podcasts, setPodcasts] = useState([]);

  useEffect(() => {
    if (!podcast) return;
    if (changed?.podcasts) setPodcasts(changed.podcasts);
    else request('podcastsList').then(({ result }) => setPodcasts(result || []));
  }, [changed, podcast]);

  const change = async (value) => {
    const { error } = await request('podcastSetAfterEpisode', { podcast, after_episode: value });
    if (error) return;
    setPodcasts((list) => list.map((entry) => (
      entry.id === podcast ? { ...entry, after_episode: value } : entry
    )));
  };

  return [podcasts.find(({ id }) => id === podcast)?.after_episode || 'stop', change];
};

export default useAfterEpisode;
