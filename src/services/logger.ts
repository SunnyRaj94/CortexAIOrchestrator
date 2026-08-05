import { config } from '../config';
import { api } from './api';

export interface LogPayload {
  timestamp: string;
  level: 'debug' | 'info' | 'warn' | 'error';
  message: string;
  meta?: any;
}

class Logger {
  private formatLog(level: 'debug' | 'info' | 'warn' | 'error', message: string, meta?: any): LogPayload {
    return {
      timestamp: new Date().toISOString(),
      level,
      message,
      meta,
    };
  }

  private async writeLog(payload: LogPayload) {
    if (config.enableConsoleLogs) {
      const prefix = `[${payload.timestamp}] [${payload.level.toUpperCase()}]`;
      if (payload.level === 'error') {
        console.error(prefix, payload.message, payload.meta || '');
      } else if (payload.level === 'warn') {
        console.warn(prefix, payload.message, payload.meta || '');
      } else {
        console.log(prefix, payload.message, payload.meta || '');
      }
    }

    if (config.enableFileLogs) {
      try {
        await api.appendLog(payload);
      } catch (err) {
        console.error('Failed to append log to log file:', err);
      }
    }
  }

  async info(message: string, meta?: any) {
    await this.writeLog(this.formatLog('info', message, meta));
  }

  async warn(message: string, meta?: any) {
    await this.writeLog(this.formatLog('warn', message, meta));
  }

  async error(message: string, meta?: any) {
    await this.writeLog(this.formatLog('error', message, meta));
  }

  async cmd(commandName: string, meta?: any) {
    const message = `[CMD: ${commandName}] Executed command`;
    await this.writeLog(this.formatLog('info', message, meta));
  }
}

export const logger = new Logger();
