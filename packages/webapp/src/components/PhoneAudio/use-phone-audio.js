import { useContext, useEffect, useState } from 'react';

import PubSubContext from '../../context/pubsub/context';
import request, { requestErrorMessage } from '../../utils/request';
import { PHONE_AUDIO_TOPIC } from '../../config';

// The phones and which one may play: undefined while loading, null when the plugin does not run.
const usePhoneAudio = () => {
  const { state: { [PHONE_AUDIO_TOPIC]: published } = {} } = useContext(PubSubContext);
  const [status, setStatus] = useState(undefined);
  const [error, setError] = useState(null);

  useEffect(() => {
    request('phoneAudioStatus').then(({ result }) => setStatus(result || null));
  }, []);

  useEffect(() => {
    if (published) setStatus(published);
  }, [published]);

  const run = async (command, args) => {
    setError(null);
    const { result, error: failed } = await request(command, args);
    if (failed) setError(requestErrorMessage(failed) || String(failed.message || failed));
    else if (result) setStatus(result);
  };

  return { error, run, status };
};

export default usePhoneAudio;
