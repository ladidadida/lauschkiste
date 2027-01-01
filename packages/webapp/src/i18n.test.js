import { createInstance } from 'i18next';
import { expect, test } from 'vitest';
import i18n from './i18n';

test('translation files are requested with the build id', () => {
  const { v } = i18n.options.backend.queryStringParams;
  expect(v).toMatch(/^[a-z0-9]+$/);
});

test('a text that is empty on purpose stays empty', async () => {
  const { returnEmptyString } = i18n.options;
  const texts = createInstance();
  await texts.init({ lng: 'en', returnEmptyString, resources: { en: { translation: { none: '' } } } });
  expect(texts.t('none')).toBe('');
});
