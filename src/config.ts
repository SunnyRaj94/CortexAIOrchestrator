export interface AppConfig {
  logFilePath: string;
  logLevel: 'debug' | 'info' | 'warn' | 'error';
  enableConsoleLogs: boolean;
  enableFileLogs: boolean;
}

export const config: AppConfig = {
  logFilePath: ((import.meta as any).env?.VITE_LOG_FILE_PATH as string) || 'data/logs/logfile',
  logLevel: ((import.meta as any).env?.VITE_LOG_LEVEL as any) || 'info',
  enableConsoleLogs: true,
  enableFileLogs: true,
};
