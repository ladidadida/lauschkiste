import { useState } from 'react';
import { useTranslation } from 'react-i18next';

import { IconButton, Menu, MenuItem } from '@mui/material';
import QueuePlayNextIcon from '@mui/icons-material/QueuePlayNext';

import { AFTER_EPISODE } from '../../../config';

// What plays when an episode of the podcast has ended.
const AfterEpisode = ({ onChange, value }) => {
  const { t } = useTranslation();
  const [anchor, setAnchor] = useState(null);

  return (
    <>
      <IconButton
        aria-label={t('player.after-episode.title')}
        color={value === 'stop' ? 'default' : 'primary'}
        onClick={(event) => setAnchor(event.currentTarget)}
        title={t('player.after-episode.title')}
      >
        <QueuePlayNextIcon />
      </IconButton>
      <Menu anchorEl={anchor} onClose={() => setAnchor(null)} open={Boolean(anchor)}>
        {AFTER_EPISODE.map((choice) => (
          <MenuItem
            key={choice}
            onClick={() => {
              setAnchor(null);
              onChange(choice);
            }}
            selected={choice === value}
          >
            {t(`player.after-episode.${choice}`)}
          </MenuItem>
        ))}
      </Menu>
    </>
  );
};

export default AfterEpisode;
