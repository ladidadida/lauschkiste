import { Stack } from '@mui/material';

import AfterEpisode from '../../components/Player/actions/after-episode';
import PhoneSource from '../../components/Player/actions/phone-source';
import Queue from '../../components/Player/actions/queue';
import SleepTimer from '../../components/Player/actions/sleep-timer';
import Speed from '../../components/Player/actions/speed';
import useAfterEpisode from '../../components/Player/actions/use-after-episode';
import { playingKind } from '../../components/Player/playback-context';

const TOUCH_SIZE = {
  '& .MuiIconButton-root': { height: 56, width: 56 },
  '& .MuiButton-root': { fontSize: '1rem', minHeight: 56, minWidth: 64 },
  '& .MuiSvgIcon-root': { fontSize: 32 },
};

const PodcastOption = ({ podcast }) => {
  const [value, change] = useAfterEpisode(podcast);
  return <AfterEpisode onChange={change} value={value} />;
};

// What the settings of the kiosk add to the player; all of it is off unless switched on.
const Actions = ({ settings, status }) => {
  const kind = playingKind(status);
  const podcast = kind === 'podcast' ? status.context.args?.podcast : undefined;
  const isSpoken = kind === 'audiobook' || kind === 'podcast';
  const options = settings.show_playback_options && isSpoken;
  const queue = settings.show_queue && kind !== 'radio' && kind !== 'phone';

  if (!options && !queue && !settings.show_sleep_timer && !settings.show_phone) return null;
  return (
    <Stack direction="row" sx={{ alignItems: 'center', justifyContent: 'space-evenly', ...TOUCH_SIZE }}>
      {queue && <Queue kind={kind} length={status?.playlist_length || 0} position={status?.position} />}
      {options && <Speed speed={status?.speed} />}
      {options && podcast && <PodcastOption podcast={podcast} />}
      {settings.show_sleep_timer &&
        <SleepTimer kind={kind} onlyNow stopAfterCurrent={Boolean(status?.stop_after_current)} />
      }
      {settings.show_phone && <PhoneSource />}
    </Stack>
  );
};

export default Actions;
