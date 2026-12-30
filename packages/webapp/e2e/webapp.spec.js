import { expect, test } from '@playwright/test';

import { mockBackend } from './backend-mock.js';

async function expectStableLayout(page) {
  await expect(page.locator('#root')).not.toBeEmpty();
  await expect(page.locator('.MuiBottomNavigation-root')).toBeVisible();

  const layout = await page.evaluate(() => {
    const actions = Array.from(
      document.querySelectorAll('.MuiBottomNavigationAction-root'),
      element => element.getBoundingClientRect(),
    );
    const nav = document.querySelector('.MuiBottomNavigation-root')
      .getBoundingClientRect();
    const actionRows = Array.from(document.querySelectorAll('.MuiListItem-root'));

    return {
      horizontalOverflow: document.documentElement.scrollWidth > window.innerWidth,
      navWithinViewport: nav.top >= 0 && nav.bottom <= window.innerHeight + 1,
      overlappingContentActions: actionRows.some(row => {
        const text = row.querySelector('.MuiListItemText-root');
        const action = row.querySelector(
          '.MuiButton-root, .MuiIconButton-root, .MuiSwitch-root',
        );
        if (!text || !action) {
          return false;
        }

        const textRect = text.getBoundingClientRect();
        const actionRect = action.getBoundingClientRect();
        return (
          textRect.left < actionRect.right &&
          textRect.right > actionRect.left &&
          textRect.top < actionRect.bottom &&
          textRect.bottom > actionRect.top
        );
      }),
      overlappingActions: actions.some((action, index) => (
        actions.slice(index + 1).some(other => (
          action.left < other.right &&
          action.right > other.left &&
          action.top < other.bottom &&
          action.bottom > other.top
        ))
      )),
    };
  });

  expect(layout).toEqual({
    horizontalOverflow: false,
    navWithinViewport: true,
    overlappingContentActions: false,
    overlappingActions: false,
  });
}

async function expectAbove(top, bottom) {
  const [topBox, bottomBox] = await Promise.all([
    top.boundingBox(),
    bottom.boundingBox(),
  ]);

  expect(topBox.y + topBox.height).toBeLessThanOrEqual(bottomBox.y);
}

function collectConsoleErrors(page) {
  const errors = [];
  page.on('console', message => {
    if (message.type() === 'error') {
      errors.push(message.text());
    }
  });
  return errors;
}

const routes = [
  {
    name: 'player',
    path: '/',
    ready: '#player',
    text: 'One More Time',
  },
  {
    name: 'library',
    path: '/#/library/music/albums',
    ready: '#library',
    text: 'Discovery',
  },
  {
    name: 'cards',
    path: '/#/cards',
    ready: '#cards',
    text: '0001234567',
  },
  {
    name: 'settings',
    path: '/#/settings/status',
    ready: '#settings',
    text: '3.7.0-alpha',
  },
];

for (const route of routes) {
  test(`${route.name} route renders`, async ({ page }) => {
    const consoleErrors = collectConsoleErrors(page);
    await mockBackend(page);
    await page.goto(route.path);
    await expect(page.locator(route.ready)).toBeVisible();
    await expect(page.getByText(route.text, { exact: false }).first()).toBeVisible();
    await expectStableLayout(page);
    if (route.name === 'library') {
      await expectAbove(
        page.getByRole('tab', { name: 'Music' }),
        page.getByText('Discovery', { exact: true }),
      );
    }
    if (route.name === 'cards') {
      await expectAbove(
        page.getByRole('heading', { name: 'Cards' }),
        page.getByText('0001234567', { exact: true }),
      );
    }
    await expect(page).toHaveScreenshot(`${route.name}.png`);
    expect(consoleErrors).toEqual([]);
  });
}

test('bottom navigation changes routes', async ({ page }) => {
  const consoleErrors = collectConsoleErrors(page);
  await mockBackend(page);
  await page.goto('/');

  await page.getByRole('link', { name: 'Library' }).click();
  await expect(page).toHaveURL(/#\/library\/continue$/);

  await page.getByRole('link', { name: 'Settings' }).click();
  await expect(page).toHaveURL(/#\/settings$/);

  await page.getByRole('link', { name: /^Cards/ }).click();
  await page.getByRole('link', { name: 'Open the card list' }).click();
  await expect(page).toHaveURL(/#\/cards$/);
  await expect(page.getByRole('link', { name: 'Settings' })).toHaveClass(/Mui-selected/);
  expect(consoleErrors).toEqual([]);
});

test('player backdrop covers its full width across the md breakpoint', async ({ page }, testInfo) => {
  test.skip(testInfo.project.name !== 'desktop');
  const consoleErrors = collectConsoleErrors(page);
  await page.setViewportSize({ width: 800, height: 800 });
  await mockBackend(page, { showCovers: true });
  await page.goto('/');

  await expect(page.locator('#player img')).toBeVisible();
  for (const width of [800, 899, 900]) {
    await page.setViewportSize({ width, height: 800 });
    const [playerBox, backdropBox] = await Promise.all([
      page.locator('#player').boundingBox(),
      page.getByTestId('player-backdrop').boundingBox(),
    ]);

    expect(backdropBox.x).toBeCloseTo(playerBox.x, 0);
    expect(backdropBox.width).toBeCloseTo(playerBox.width, 0);
    expect(playerBox.width).toBeCloseTo(width < 900 ? width : width / 2, 0);
  }

  await page.setViewportSize({ width: 899, height: 800 });
  await expect(page).toHaveScreenshot('player-899.png');
  expect(consoleErrors).toEqual([]);
});

test('encoded library folder routes preserve the folder path', async ({ page }) => {
  const consoleErrors = collectConsoleErrors(page);
  const { libraryCalls } = await mockBackend(page);
  await page.goto('/#/library/music/folders/music%2FRock');

  await expect.poll(() => libraryCalls).toContain('music/Rock');
  await expect(page).toHaveURL(/#\/library\/music\/folders\/music%2FRock$/);
  await expect(page.getByRole('link', { name: 'Library' })).toHaveClass(/Mui-selected/);
  await expect(page.getByText('sample.mp3')).toBeVisible();
  await expectStableLayout(page);
  expect(consoleErrors).toEqual([]);
});

test('folder views stay within their type folder', async ({ page }) => {
  const consoleErrors = collectConsoleErrors(page);
  const { libraryCalls } = await mockBackend(page);
  await page.goto('/#/library/music/folders/..%2Fsettings');

  await expect(page).toHaveURL(/#\/library\/music\/folders\/music$/);
  await expect.poll(() => libraryCalls).toContain('music');
  expect(libraryCalls).not.toContain('../settings');
  expect(consoleErrors).toEqual([]);
});

test('music views replace the current nested route', async ({ page }) => {
  const consoleErrors = collectConsoleErrors(page);
  await mockBackend(page);
  await page.goto('/#/library/music/folders/music%2FRock?cardId=123');

  await page.getByRole('tab', { name: 'Albums' }).click();

  await expect(page).toHaveURL(/#\/library\/music\/albums\?cardId=123$/);
  await expect(page.getByText('Discovery', { exact: true })).toBeVisible();
  expect(consoleErrors).toEqual([]);
});

test('library playback preserves provider and content URI', async ({ page }) => {
  const consoleErrors = collectConsoleErrors(page);
  const { apiCalls } = await mockBackend(page, { streamingLibrary: true });
  await page.goto('/#/library/music/albums');

  await page.getByRole('button', { name: 'Streaming' }).click();
  await expect(page.getByText('Discovery', { exact: true })).toHaveCount(0);

  await page.getByText('Bedtime Stories', { exact: true }).click();
  await expect(page.getByText('Chapter One', { exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Play' }).click();

  await expect.poll(() => (
    apiCalls.find(call => call.path === '/api/v1/player/album')?.body
  )).toEqual({
    album: 'Bedtime Stories',
    albumartist: 'Family',
    content_uri: 'service:playlist:bedtime',
    provider: 'streaming',
  });
  expect(consoleErrors).toEqual([]);
});

test('cards route shows its loading state while the API is pending', async ({ page }) => {
  const consoleErrors = collectConsoleErrors(page);
  let releaseApi;
  const apiGate = new Promise(resolve => {
    releaseApi = resolve;
  });

  await mockBackend(page, { apiGate });
  await page.goto('/#/cards');

  await expect(page.getByRole('progressbar')).toBeVisible();
  releaseApi();
  await expect(page.getByText('0001234567')).toBeVisible();
  expect(consoleErrors).toEqual([]);
});

test('API failures leave navigation and an error state available', async ({ page }) => {
  await mockBackend(page, { failApi: true });
  await page.goto('/#/cards');

  await expect(page.getByText('An error occurred while loading cards list.')).toBeVisible();
  await expect(page.getByRole('link', { name: 'Settings' })).toBeVisible();
  await expectStableLayout(page);
});

test('saving a card sends its action id and named arguments', async ({ page }) => {
  const consoleErrors = collectConsoleErrors(page);
  const { apiCalls } = await mockBackend(page);
  await page.goto('/#/cards/0001234567/edit');

  await page.getByRole('button', { name: 'Save' }).click();

  await expect.poll(() => (
    apiCalls.find(call => call.method === 'POST' && call.path === '/api/v1/cards')?.body
  )).toEqual({
    action: 'player.play',
    args: {},
    card_id: '0001234567',
    overwrite: true,
  });
  expect(consoleErrors).toEqual([]);
});

test('the on-screen keyboard types into a text field on the kiosk display only', async ({ page }) => {
  await mockBackend(page);
  await page.goto('/#/library/music/albums');
  await page.locator('#library').getByRole('button', { name: /search/i }).click();
  await expect(page.locator('#library-search')).toBeFocused();
  await expect(page.locator('.on-screen-keyboard')).toHaveCount(0);

  await page.goto('/?kiosk#/library/music/albums');
  await page.locator('#library').getByRole('button', { name: /search/i }).click();
  const keyboard = page.locator('.on-screen-keyboard');
  await expect(keyboard).toBeVisible();
  await keyboard.locator('[data-skbtn="q"]').click();
  await keyboard.locator('[data-skbtn="{shift}"]').click();
  await keyboard.locator('[data-skbtn="A"]').click();
  await expect(page.locator('#library-search')).toHaveValue('qA');
  await keyboard.locator('[data-skbtn="{close}"]').click();
  await expect(keyboard).toHaveCount(0);
});

test('the kiosk app plays from big tiles and follows its settings', async ({ page }) => {
  const consoleErrors = collectConsoleErrors(page);
  const { apiCalls, publishEvent } = await mockBackend(page);
  await page.goto('/kiosk.html');

  await expect(page.getByText('One More Time')).toBeVisible();
  for (const name of ['Playing', 'Continue', 'Music', 'Audiobooks', 'Radio', 'Podcasts']) {
    await expect(page.getByRole('button', { name })).toBeVisible();
  }
  await expect(page.getByRole('button', { name: 'Settings' })).toHaveCount(0);

  await page.getByRole('button', { name: 'Music' }).click();
  await page.getByRole('button', { name: /Discovery/ }).click();
  await expect.poll(() => apiCalls.find(call => call.path === '/api/v1/player/album')?.body)
    .toMatchObject({ album: 'Discovery', albumartist: 'Daft Punk' });
  await expect(page.getByTestId('kiosk-player')).toBeVisible();

  await page.getByRole('button', { name: 'Radio' }).click();
  await page.getByRole('button', { name: /Kinderradio/ }).click();
  await expect.poll(() => apiCalls.find(call => call.path === '/api/v1/radio/play')?.body)
    .toEqual({ station: 'kids' });

  await page.getByRole('button', { name: 'Podcasts' }).click();
  await page.getByRole('button', { name: /Maus Podcast/ }).click();
  await page.getByRole('button', { name: /Der erste Tag/ }).click();
  await expect.poll(() => apiCalls.find(call => call.path === '/api/v1/podcasts/play')?.body)
    .toEqual({ podcast: 'pod1', episode: 'e1' });

  publishEvent('kiosk_standard.settings', {
    show_audiobooks: true, show_continue: false, show_music: true, show_podcasts: true, show_radio: false,
    show_volume: false, start_page: 'player', text_size: 'huge', theme: 'night',
  });
  await expect(page.getByRole('button', { name: 'Radio' })).toHaveCount(0);
  await expect(page.getByRole('button', { name: 'Continue' })).toHaveCount(0);
  expect(consoleErrors).toEqual([]);
});

test('the kiosk player offers the phone, the timer, the queue and the speed only when switched on', async ({ page }) => {
  const consoleErrors = collectConsoleErrors(page);
  await page.setViewportSize({ width: 800, height: 480 });
  const phones = [{ id: 'AA:01', name: "Mum's phone", connected: true, connecting: false, playing: false }];
  const { apiCalls, publishEvent, subscribedTopics } = await mockBackend(page, {
    phoneAudio: { available: true, choice: 'auto', phones, unreachable: null, pairing_seconds: null },
  });
  await page.goto('/kiosk.html');
  await expect.poll(() => subscribedTopics.has('player.status')).toBe(true);
  publishEvent('player.status', {
    provider: 'local_audio', state: 'play', title: 'Der erste Tag', file: 'e1.mp3', position: 0, playlist_length: 3,
    elapsed: 1, duration: 60, speed: 1, context: { action: 'podcasts.play', kind: 'podcast', args: { podcast: 'pod1' } },
  });
  await expect(page.getByText('Der erste Tag')).toBeVisible();
  const added = ['Phone as source', 'Sleep timer', 'Playback speed', 'After this episode', 'Up next']
    .map(name => page.getByRole('button', { name }));
  for (const button of added) await expect(button).toHaveCount(0);
  await expect(page.getByText("Mum's phone is connected.")).toHaveCount(0);

  const all = {
    show_audiobooks: true, show_continue: true, show_music: true, show_podcasts: true, show_radio: true,
    show_volume: true, start_page: 'player', text_size: 'large', theme: 'night',
    show_phone: true, show_playback_options: true, show_queue: true, show_sleep_timer: true,
  };
  publishEvent('kiosk_standard.settings', all);
  for (const button of added) {
    await expect(button).toBeVisible();
    expect((await button.boundingBox()).height).toBeGreaterThanOrEqual(48);
  }
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);

  await page.getByRole('button', { name: 'Sleep timer' }).click();
  await expect(page.getByLabel('At every start')).toHaveCount(0);
  await page.getByRole('button', { name: 'Close' }).click();
  await page.getByRole('button', { name: 'Switch to the phone' }).click();
  await expect.poll(() => apiCalls.some(({ path }) => path === '/api/v1/phone_audio/play')).toBe(true);
  expect(consoleErrors).toEqual([]);
});

test('the screen settings offer the kiosk and its app', async ({ page }) => {
  await mockBackend(page);
  await page.goto('/#/settings/screen');
  await expect(page.getByText('Show the kiosk app on the screen')).toBeVisible();
  await expect(page.getByText('Offer radio')).toBeVisible();
});

test('the system page offers restart first and a language that switches the web app', async ({ page }) => {
  const { apiCalls } = await mockBackend(page);
  await page.goto('/#/settings/system');
  await expect(page.getByText('Restart Lauschkiste', { exact: true })).toBeVisible();
  await page.getByLabel('Language of the web app').click();
  await page.getByRole('option', { name: 'Deutsch' }).click();
  await expect.poll(() => (
    apiCalls.find(call => call.method === 'PUT' && call.path === '/api/v1/settings')?.body
  )).toEqual({ settings: { language: 'de' } });
  await expect(page.getByText('Lauschkiste neu starten')).toBeVisible();
});

test('playback settings switch audio outputs and save module settings', async ({ page }) => {
  const consoleErrors = collectConsoleErrors(page);
  const { apiCalls } = await mockBackend(page);
  await page.goto('/#/settings/playback');

  const rewind = page.getByRole('slider', { name: 'Go back when continuing (seconds)' });
  await rewind.focus();
  await rewind.press('Home');
  for (let i = 0; i < 25; i += 1) await rewind.press('ArrowRight');
  await page.getByRole('button', { name: 'Save' }).first().click();
  await expect.poll(() => (
    apiCalls.find(call => call.method === 'PUT' && call.path === '/api/v1/settings/modules/audiobooks')?.body
  )).toEqual({ values: { rewind_sec: 25 } });

  await page.getByLabel('Bluetooth headset').check();
  await expect.poll(() => (
    apiCalls.find(call => call.method === 'PUT' && call.path === '/api/v1/volume/outputs/active')?.body
  )).toEqual({ name: 'secondary' });
  expect(consoleErrors).toEqual([]);
});

test('plugins can be switched on', async ({ page }) => {
  const consoleErrors = collectConsoleErrors(page);
  const { apiCalls } = await mockBackend(page);
  await page.goto('/#/settings/plugins');

  await expect(page.getByRole('switch', { name: 'battery on/off' })).toBeDisabled();
  await expect(page.getByText('Needs I²C. Switch on the device plugin of your machine first.')).toBeVisible();
  await expect(page.getByRole('switch', { name: 'device_raspberry_pi on/off' })).toHaveCount(0);
  await page.getByRole('combobox', { name: 'This machine' }).click();
  await page.getByRole('option', { name: /Detected: Raspberry Pi 3 Model B/ }).click();
  await expect.poll(() => (
    apiCalls.find(call => call.method === 'PUT' && call.path === '/api/v1/plugins/device_raspberry_pi')?.body
  )).toEqual({ enabled: true });
  expect(consoleErrors).toEqual([]);
});

test('hardware page shows used pins, conflicts and pending boot changes', async ({ page }) => {
  const consoleErrors = collectConsoleErrors(page);
  await mockBackend(page);
  await page.goto('/#/settings/hardware');

  await expect(page.getByText('Raspberry Pi 3 Model B')).toBeVisible();
  await expect(page.getByText('I²C 1: battery: MAX17048')).toBeVisible();
  await expect(page.getByRole('cell', { name: 'power_button: button, gpio_controls: button next' })).toBeVisible();
  await expect(page.getByText('Used twice: GPIO17.', { exact: false })).toBeVisible();
  await expect(page.getByText('lauschctl setup raspi')).toBeVisible();
  await expect(page.getByRole('cell', { name: 'GPIO27 (pin 13)' })).toBeHidden();
  await page.getByRole('button', { name: 'Show 1 free pin' }).click();
  await expect(page.getByRole('cell', { name: 'GPIO27 (pin 13)' })).toBeVisible();
  expect(consoleErrors).toEqual([]);
});

test('hardware page offers a detected device when none is enabled', async ({ page }) => {
  const consoleErrors = collectConsoleErrors(page);
  const { apiCalls } = await mockBackend(page);
  await page.route('**/api/v1/hardware', route => route.fulfill({
    body: JSON.stringify({ device: null, model: null, pins: [], interfaces: [], conflicts: [], unknown: [],
      boot_pending: [], detected: [{ name: 'device_raspberry_pi', model: 'Raspberry Pi 3 Model B' }] }),
    contentType: 'application/json',
  }));
  await page.goto('/#/settings/hardware');

  await expect(page.getByText(/Detected: Raspberry Pi 3 Model B/)).toBeVisible();
  await page.getByRole('button', { name: 'Switch on' }).click();
  await expect.poll(() => (
    apiCalls.find(call => call.method === 'PUT' && call.path === '/api/v1/plugins/device_raspberry_pi')?.body
  )).toEqual({ enabled: true });
  await expect(page.getByText(/Device plugin switched on/)).toBeVisible();
  expect(consoleErrors).toEqual([]);
});

test('help pages open from the navigation and from settings hints', async ({ page }) => {
  const consoleErrors = collectConsoleErrors(page);
  await mockBackend(page);
  await page.goto('/');

  await page.getByRole('link', { name: 'Help' }).click();
  await expect(page).toHaveURL(/#\/help$/);
  await page.getByRole('link', { name: /Commands on the box/ }).click();
  await expect(page.getByRole('heading', { name: 'Commands on the box' })).toBeVisible();

  await page.goto('/#/settings/cards');
  await page.getByRole('link', { name: 'More in the help' }).click();
  await expect(page).toHaveURL(/#\/help\/lauschctl\?section=reader$/);
  await expect(page.locator('#reader')).toBeInViewport();
  expect(consoleErrors).toEqual([]);
});

test('a phone that plays is shown, and the player chooses the phone', async ({ page }) => {
  const phones = [
    { id: 'AA:01', name: "Mum's phone", connected: true, connecting: false, playing: true },
    { id: 'AA:02', name: "Dad's phone", connected: false, connecting: false, playing: false },
  ];
  const { apiCalls, publishEvent, subscribedTopics } = await mockBackend(page, {
    phoneAudio: { available: true, choice: 'auto', phones, unreachable: null, pairing_seconds: null },
  });
  await page.goto('/');
  await expect.poll(() => subscribedTopics.has('player.status')).toBe(true);
  publishEvent('player.status', {
    provider: 'local_audio', state: 'play', title: 'Pippi', file: 'pippi.mp3', position: 0, playlist_length: 1,
    elapsed: 1, duration: 60, context: null,
  });
  await expect(page.getByText("Mum's phone is connected.")).toBeVisible();
  await expectStableLayout(page);
  await page.getByRole('button', { name: 'Switch to the phone' }).click();
  await expect.poll(() => apiCalls.some(({ path }) => path === '/api/v1/phone_audio/play')).toBe(true);

  publishEvent('player.status', {
    provider: 'phone', state: 'play', name: "Mum's phone", title: 'Tatort', artist: 'ARD', album: null,
    file: null, position: null, playlist_length: 0, elapsed: 12, duration: 60, context: null,
  });

  await expect(page.getByText('Tatort')).toBeVisible();
  await expect(page.getByText("From phone: Mum's phone")).toBeVisible();
  await expect(page.getByRole('button', { name: 'Pause' })).toBeEnabled();
  await expectStableLayout(page);

  await page.getByRole('button', { name: 'Phone as source' }).click();
  await page.getByRole('radio', { name: /Dad's phone/ }).click();
  await expect.poll(() => apiCalls.find(({ path }) => path === '/api/v1/phone_audio/select')?.body)
    .toEqual({ phone: 'AA:02' });
});
