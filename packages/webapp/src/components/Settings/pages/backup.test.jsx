import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, expect, test, vi } from 'vitest';

import request from '../../../utils/request';
import BackupPanel from './backup';

vi.mock('../../../utils/request', () => ({
  default: vi.fn(),
  requestErrorMessage: (error) => error?.message || null,
}));
vi.mock('react-i18next', () => ({
  useTranslation: () => ({ t: (key, options = {}) => [key, options.error].filter(Boolean).join(' ') }),
}));

const STATUS = { configured: true, running: false, last_success: null, last_error: null };

beforeEach(() => {
  request.mockReset();
  request.mockImplementation(async (command) => {
    if (command === 'backupStatus') return { result: STATUS };
    if (command === 'backupList') return { result: [{ name: 'lauschkiste-box-20261222T100000Z.tar.gz', size: 2048, modified: null }] };
    return { result: STATUS };
  });
});

test('tests the connection and backs up by hand, then shows the result', async () => {
  render(<BackupPanel />);
  expect(await screen.findByText('lauschkiste-box-20261222T100000Z.tar.gz')).toBeInTheDocument();

  fireEvent.click(screen.getByRole('button', { name: 'settings.backup.check' }));
  expect(await screen.findByText('settings.backup.check-ok')).toBeInTheDocument();
  expect(request).toHaveBeenCalledWith('backupCheck');

  fireEvent.click(screen.getByRole('button', { name: 'settings.backup.run' }));
  expect(await screen.findByText('settings.backup.run-ok')).toBeInTheDocument();
  expect(request).toHaveBeenCalledWith('backupRun');
});

test('shows why it failed', async () => {
  request.mockImplementation(async (command) => {
    if (command === 'backupStatus') return { result: STATUS };
    if (command === 'backupList') return { result: [] };
    return { error: new Error('The server refused the user name or password') };
  });
  render(<BackupPanel />);
  await waitFor(() => expect(screen.getByRole('button', { name: 'settings.backup.check' })).toBeEnabled());
  fireEvent.click(screen.getByRole('button', { name: 'settings.backup.check' }));
  expect(await screen.findByText('The server refused the user name or password')).toBeInTheDocument();
});

test('the buttons wait until a server is set', async () => {
  request.mockImplementation(async () => ({ result: { ...STATUS, configured: false } }));
  render(<BackupPanel />);
  expect(await screen.findByText('settings.backup.not-configured')).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'settings.backup.run' })).toBeDisabled();
});
