import { useContext } from 'react';

import { Stack } from '@mui/material';

import PlayerContext from '../../../context/player/context';
import { PLAYER_STATUS_TOPIC } from '../../../config';
import { playingKind } from '../playback-context';
import AfterEpisode from './after-episode';
import CardFromPlayer from './card-from-player';
import MusicSearch from './music-search';
import PhoneSource from './phone-source';
import Queue from './queue';
import SleepTimer from './sleep-timer';
import Speed from './speed';
import useAfterEpisode from './use-after-episode';

const PlayerActions = () => {
  const { state: { [PLAYER_STATUS_TOPIC]: playerstatus } } = useContext(PlayerContext);
  const kind = playingKind(playerstatus);
  const podcast = kind === 'podcast' ? playerstatus.context.args?.podcast : undefined;
  const [afterEpisode, setAfterEpisode] = useAfterEpisode(podcast);

  return (
    <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-evenly', marginY: 1 }}>
      <MusicSearch />
      {kind !== 'radio' && kind !== 'phone' &&
        <Queue kind={kind} length={playerstatus?.playlist_length || 0} position={playerstatus?.position} />
      }
      {(kind === 'audiobook' || kind === 'podcast') && <Speed speed={playerstatus?.speed} />}
      {podcast && <AfterEpisode onChange={setAfterEpisode} value={afterEpisode} />}
      {kind !== 'phone' &&
        <CardFromPlayer afterEpisode={podcast && afterEpisode} context={playerstatus?.context} />
      }
      <SleepTimer kind={kind} stopAfterCurrent={Boolean(playerstatus?.stop_after_current)} />
      <PhoneSource />
    </Stack>
  );
};

export default PlayerActions;
