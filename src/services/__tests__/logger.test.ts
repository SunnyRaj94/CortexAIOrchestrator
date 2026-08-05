import { describe, it, expect, vi, beforeEach } from 'vitest';
import { logger } from '../logger';
import { api } from '../api';
import { config } from '../../config';

describe('Logger Service', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it('uses default configurable log path data/logs/logfile', () => {
    expect(config.logFilePath).toBe('data/logs/logfile');
  });

  it('formats and logs info messages to api.appendLog', async () => {
    const appendSpy = vi.spyOn(api, 'appendLog').mockResolvedValue({ success: true, path: config.logFilePath });
    await logger.info('Test log message', { user: 'test' });
    expect(appendSpy).toHaveBeenCalledWith(
      expect.objectContaining({
        level: 'info',
        message: 'Test log message',
        meta: { user: 'test' },
      })
    );
  });

  it('formats and logs command executions with logger.cmd', async () => {
    const appendSpy = vi.spyOn(api, 'appendLog').mockResolvedValue({ success: true, path: config.logFilePath });
    await logger.cmd('/agents', { arg: 'test' });
    expect(appendSpy).toHaveBeenCalledWith(
      expect.objectContaining({
        level: 'info',
        message: '[CMD: /agents] Executed command',
        meta: { arg: 'test' },
      })
    );
  });
});
