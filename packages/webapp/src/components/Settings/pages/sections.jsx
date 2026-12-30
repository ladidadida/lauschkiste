import { useContext, useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';

import {
  Button,
  Card,
  CardContent,
  CardHeader,
  Divider,
  Typography,
} from '@mui/material';

import KeyboardArrowRightIcon from '@mui/icons-material/KeyboardArrowRight';

import PubSubContext from '../../../context/pubsub/context';
import { KIOSK_TOPIC } from '../../../config';
import request from '../../../api/request';
import Outputs from '../audio/outputs';
import CliHint from '../cli-hint';
import ModuleSettings from '../form/module-settings';
import SettingsGeneral from '../general';
import AppSwitch from '../general/app-switch';
import LanguageSelect from '../general/language-select';
import SettingsStatus from '../status';
import SystemControls from '../systemcontrols';
import PhoneAudioSettings from './phone-audio';
import SambaSettings from './samba';
import WifiSettings from './wifi';
import SettingsPage from './page';

const StatusSettings = () => {
  const { t } = useTranslation();
  return (
    <SettingsPage title={t('settings.sections.status.title')}>
      <SettingsStatus />
    </SettingsPage>
  );
};

const PlaybackSettings = () => {
  const { t } = useTranslation();
  return (
    <SettingsPage title={t('settings.sections.playback.title')}>
      <Card>
        <CardContent><Outputs /></CardContent>
      </Card>
      <CliHint commands={['lauschctl setup raspi', 'lauschctl setup audio']} section="audio"
        text={t('settings.cli.audio')} />
      <PhoneAudioSettings />
      <ModuleSettings module="volume" />
      <ModuleSettings exclude={['second_swipe_action']} module="player" />
      <ModuleSettings module="audiobooks" />
      <ModuleSettings module="podcasts" />
      <ModuleSettings module="timers" />
      <ModuleSettings module="time_limits" title={t('settings.time-limits.title')} />
      <ModuleSettings module="jingle" />
      <ModuleSettings module="input" />
    </SettingsPage>
  );
};

const CardSettings = () => {
  const { t } = useTranslation();

  return (
    <SettingsPage title={t('settings.sections.cards.title')}>
      <Card>
        <CardHeader title={t('settings.cards.list')} />
        <Divider />
        <CardContent>
          <Typography sx={{ marginBottom: 2 }}>{t('settings.cards.list-help')}</Typography>
          <Button component={Link} endIcon={<KeyboardArrowRightIcon />} to="/cards" variant="outlined">
            {t('settings.cards.open-list')}
          </Button>
        </CardContent>
      </Card>
      <ModuleSettings fields={['second_swipe_action']} module="player" title={t('settings.cards.behaviour')} />
      <ModuleSettings module="rfid" title={t('settings.cards.readers')} />
      <CliHint commands={['lauschctl setup rfid']} section="reader" text={t('settings.cli.reader')} />
    </SettingsPage>
  );
};

const LibrarySettings = () => {
  const { t } = useTranslation();
  return (
    <SettingsPage title={t('settings.sections.library.title')}>
      <SettingsGeneral />
      <ModuleSettings module="library" />
      <ModuleSettings module="cache" title={t('settings.cache.title')} />
      <SambaSettings />
    </SettingsPage>
  );
};

const ScreenSettings = () => {
  const { t } = useTranslation();
  const { state: { [KIOSK_TOPIC]: kiosk } = {} } = useContext(PubSubContext);
  return (
    <SettingsPage title={t('settings.sections.screen.title')}>
      <Card>
        <CardHeader title={t('settings.screen.keyboard')} />
        <Divider />
        <CardContent><AppSwitch name="on_screen_keyboard" texts="settings.screen" /></CardContent>
      </Card>
      <ModuleSettings module="display" />
      <ModuleSettings module="kiosk" />
      {kiosk?.app && <ModuleSettings module={kiosk.app} />}
      <CliHint commands={['lauschctl setup kiosk']} section="kiosk" text={t('settings.cli.kiosk')} />
    </SettingsPage>
  );
};

const SystemSettings = () => {
  const { t } = useTranslation();
  const [restarting, setRestarting] = useState(false);
  return (
    <SettingsPage title={t('settings.sections.system.title')}>
      <Card>
        <CardHeader title={t('settings.system.service')} />
        <Divider />
        <CardContent>
          <Typography sx={{ marginBottom: 2 }} variant="body2">{t('settings.system.restart-help')}</Typography>
          <Button
            disabled={restarting}
            onClick={() => {
              setRestarting(true);
              request('restartService');
            }}
            variant="outlined"
          >
            {restarting ? t('settings.restart.running') : t('settings.restart.button')}
          </Button>
        </CardContent>
      </Card>
      <SystemControls />
      <WifiSettings />
      <Card>
        <CardHeader title={t('settings.language.section')} />
        <Divider />
        <CardContent><LanguageSelect /></CardContent>
      </Card>
      <ModuleSettings module="system" />
      <CliHint commands={['lauschctl update']} section="update" text={t('settings.cli.update')} />
      <CliHint commands={['lauschctl setup autohotspot', 'lauschctl setup boot']}
        text={t('settings.cli.system')} />
    </SettingsPage>
  );
};

export { CardSettings, LibrarySettings, PlaybackSettings, ScreenSettings, StatusSettings, SystemSettings };
