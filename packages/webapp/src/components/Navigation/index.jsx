import {
  Link,
  matchPath,
  useLocation,
} from 'react-router-dom';
import { useTranslation } from 'react-i18next';

import BottomNavigation from '@mui/material/BottomNavigation';
import BottomNavigationAction from '@mui/material/BottomNavigationAction';
import HomeIcon from '@mui/icons-material/Home';
import MusicNoteIcon from '@mui/icons-material/MusicNote';
import HelpOutlineIcon from '@mui/icons-material/HelpOutlineOutlined';
import SettingsIcon from '@mui/icons-material/Settings';

const navigationItems = [
  {
    icon: HomeIcon,
    labelKey: 'navigation.start',
    matchPatterns: [{ path: '/', end: true }],
    to: '/',
  },
  {
    icon: MusicNoteIcon,
    labelKey: 'navigation.library',
    matchPatterns: [{ path: '/library/*' }],
    to: '/library',
  },
  {
    icon: SettingsIcon,
    labelKey: 'navigation.settings',
    matchPatterns: [{ path: '/settings/*' }, { path: '/cards/*' }],
    to: '/settings',
  },
  {
    icon: HelpOutlineIcon,
    labelKey: 'navigation.help',
    matchPatterns: [{ path: '/help/*' }],
    to: '/help',
  },
];

export default function Navigation() {
  const { t } = useTranslation();
  const { pathname } = useLocation();
  const value = navigationItems.find(({ matchPatterns }) => (
    matchPatterns.some((pattern) => matchPath(pattern, pathname))
  ))?.to ?? false;

  return (
    <BottomNavigation
      value={value}
      showLabels
      sx={{
        width: '100%',
        position: 'fixed',
        bottom: 0,
        left: 0,
        height: '65px',
        // Own compositing layer: mobile browsers otherwise leave a fixed bar off-screen after the address bar
        // collapses, until the next scroll.
        transform: 'translateZ(0)',
        willChange: 'transform',
        zIndex: (theme) => theme.zIndex.appBar,
      }}
    >
      {navigationItems.map(({
        icon: Icon,
        labelKey,
        to,
      }) => (
        <BottomNavigationAction
          component={Link}
          icon={<Icon />}
          key={to}
          label={t(labelKey)}
          nativeButton={false}
          to={to}
          value={to}
        />
      ))}
    </BottomNavigation>
  );
}
