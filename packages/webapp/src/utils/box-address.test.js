import { afterEach, expect, test, vi } from 'vitest';

import { addressOf, continueAt, reachable } from './box-address';

afterEach(() => vi.unstubAllGlobals());

test('the same page is opened at the other address', () => {
  const assign = vi.fn();
  vi.stubGlobal('location', { protocol: 'http:', port: '8080', pathname: '/', search: '', hash: '#/settings/system', assign });
  continueAt('192.168.0.82');
  expect(assign).toHaveBeenCalledWith('http://192.168.0.82:8080/#/settings/system');
  expect(addressOf('box.local')).toBe('http://box.local:8080');
});

test('an address counts as reachable when anything answers there', async () => {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValueOnce({}).mockRejectedValueOnce(new TypeError('Failed to fetch')));
  expect(await reachable('192.168.0.82')).toBe(true);
  expect(await reachable('192.168.0.82')).toBe(false);
});
