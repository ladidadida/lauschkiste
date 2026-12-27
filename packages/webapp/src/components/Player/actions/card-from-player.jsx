import { useContext, useEffect, useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';

import {
  Alert,
  Button,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  IconButton,
  MenuItem,
  Stack,
  TextField,
  Typography,
} from '@mui/material';

import NfcIcon from '@mui/icons-material/Nfc';

import PubSubContext from '../../../context/pubsub/context';
import request, { requestErrorMessage } from '../../../utils/request';
import { AFTER_EPISODE, CARD_DETECTED_TOPIC } from '../../../config';

const LEARN_SECONDS = 60;

// Put what is playing on the next card placed on the reader. For a podcast (`afterEpisode` is set) the card
// plays this episode or the next unheard one, and stores what plays after it.
const CardFromPlayer = ({ afterEpisode, context }) => {
  const { t } = useTranslation();
  const [open, setOpen] = useState(false);
  const [step, setStep] = useState('waiting');
  const [card, setCard] = useState(null);
  const [error, setError] = useState('');
  const { state: { [CARD_DETECTED_TOPIC]: detected } = {} } = useContext(PubSubContext);
  const seen = useRef(null);
  const [playable, setPlayable] = useState(null);
  const [anyEpisode, setAnyEpisode] = useState(false);
  const [after, setAfter] = useState('stop');

  const cardArgs = () => {
    if (!afterEpisode) return playable.args || {};
    const { podcast, episode } = playable.args;
    return { podcast, ...(anyEpisode ? {} : { episode }), after_episode: after };
  };

  const save = async (cardId) => {
    const { error: requestError } = await request('registerCard', {
      card_id: cardId, action: playable.action, args: cardArgs(), overwrite: true,
    });
    if (requestError) {
      setError(requestErrorMessage(requestError) || t('player.card.error'));
      setStep('error');
      return;
    }
    setStep('done');
  };

  useEffect(() => {
    if (!open || step !== 'waiting' || !detected || detected === seen.current || !detected.learned) return;
    seen.current = detected;
    setCard(detected);
    if (detected.registered) setStep('confirm');
    else save(detected.card_id);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [detected, open, step]);

  const start = () => {
    seen.current = detected;
    setCard(null);
    setError('');
    setPlayable(context);
    setAnyEpisode(false);
    setAfter(afterEpisode || 'stop');
    setStep('waiting');
    setOpen(true);
    request('rfidLearn', { seconds: LEARN_SECONDS });
  };

  const close = () => {
    if (step === 'waiting') request('rfidStopLearning');
    setOpen(false);
  };

  return (
    <>
      <IconButton
        aria-label={t('player.card.title')}
        disabled={!context?.action}
        onClick={start}
        title={t('player.card.title')}
      >
        <NfcIcon />
      </IconButton>
      <Dialog fullWidth maxWidth="xs" onClose={close} open={open}>
        <DialogTitle>{t('player.card.title')}</DialogTitle>
        <DialogContent>
          {afterEpisode && (step === 'waiting' || step === 'confirm') &&
            <Stack spacing={2} sx={{ marginBottom: 3, marginTop: 1 }}>
              <TextField
                label={t('player.card.episode')}
                onChange={(event) => setAnyEpisode(event.target.value === 'any')}
                select
                value={anyEpisode ? 'any' : 'this'}
              >
                <MenuItem value="this">{t('player.card.this-episode')}</MenuItem>
                <MenuItem value="any">
                  {t(`cards.controls.actions.podcasts.${after === 'newer' ? 'oldest' : 'newest'}-unheard`)}
                </MenuItem>
              </TextField>
              <TextField
                label={t('cards.controls.actions.podcasts.after-episode')}
                onChange={(event) => setAfter(event.target.value)}
                select
                value={after}
              >
                {AFTER_EPISODE.map((value) => (
                  <MenuItem key={value} value={value}>{t(`player.after-episode.${value}`)}</MenuItem>
                ))}
              </TextField>
            </Stack>
          }
          {step === 'waiting' &&
            <Stack direction="row" spacing={2} sx={{ alignItems: 'center' }}>
              <CircularProgress size={28} />
              <Typography>{anyEpisode ? t('player.card.place-any') : t('player.card.place', { title: playable?.title || '' })}</Typography>
            </Stack>
          }
          {step === 'confirm' &&
            <Typography>{t('player.card.overwrite', { card: card?.card_id })}</Typography>
          }
          {step === 'done' &&
            <Alert severity="success">{
              anyEpisode
                ? t('player.card.done-any', { card: card?.card_id })
                : t('player.card.done', { card: card?.card_id, title: playable?.title || '' })
            }</Alert>
          }
          {step === 'error' && <Alert severity="error">{error}</Alert>}
        </DialogContent>
        <DialogActions>
          {step === 'confirm' &&
            <Button color="warning" onClick={() => save(card.card_id)} variant="contained">
              {t('player.card.overwrite-confirm')}
            </Button>
          }
          <Button onClick={close}>
            {step === 'done' ? t('general.buttons.close') : t('general.buttons.cancel')}
          </Button>
        </DialogActions>
      </Dialog>
    </>
  );
};

export default CardFromPlayer;
