# Spec Design: Universal Markdown Support & Configurable Global Logger

## Date
2026-08-05

## Status
Approved by User

---

## 1. Overview & Objectives

1. **Universal Markdown Support**: Ensure all system events (`system_message`), slash command outputs (e.g. `/agents`, `/help`), user prompts, and agent messages pass through `MarkdownRenderer` instead of raw `<pre>` tags. This fixes raw markdown strings (tables, headings `###`, code blocks) rendering unformatted in the UI.
2. **Configurable Global Logger**: Implement a centralized global logger utility (`src/services/logger.ts`) with configurable log destination (`data/logs/logfile` defined in `src/config.ts`). Logs all command executions, API calls, SSE streaming events, and system errors to both the browser console and the log file storage backend.

---

## 2. Architecture & Components

### 2.1 Repository Configuration (`src/config.ts`)
- Centralized configuration for logger and app defaults:
```typescript
export interface AppConfig {
  logFilePath: string;
  logLevel: 'debug' | 'info' | 'warn' | 'error';
  enableConsoleLogs: boolean;
  enableFileLogs: boolean;
}

export const config: AppConfig = {
  logFilePath: (import.meta.env.VITE_LOG_FILE_PATH as string) || 'data/logs/logfile',
  logLevel: (import.meta.env.VITE_LOG_LEVEL as any) || 'info',
  enableConsoleLogs: true,
  enableFileLogs: true,
};
```

### 2.2 Global Logger Utility (`src/services/logger.ts`)
- Singleton logger providing typed logging methods:
  - `logger.info(message: string, meta?: any)`
  - `logger.warn(message: string, meta?: any)`
  - `logger.error(message: string, meta?: any)`
  - `logger.cmd(commandName: string, payload?: any)`
- Formats log entries into standard log string format:
  `[ISO-TIMESTAMP] [LEVEL] Message { metadata }`
- Sends log entries to `api.appendLog()` for file persistence in `data/logs/logfile`.

### 2.3 Universal Markdown in ChatView (`src/components/ChatView.tsx`)
- Refactor `isSystem` event handling in `ChatView.tsx`:
  - Replace `<pre className="...">` rendering with `<MarkdownRenderer content={systemContent} />`.
  - Parse object/JSON payloads cleanly into formatted markdown code blocks.
- Ensure user prompts and agent response events consistently use `MarkdownRenderer`.

---

## 3. Data Flow & Backend Log Integration

1. When a user executes a command or message in `ClaudeInputBox`:
   - `logger.cmd('user_submit', { content, attachedFiles })` is triggered.
2. When API requests or SSE events occur:
   - `logger.info('sse_event', { event_type: evt.event_type })` or `logger.error(...)` is triggered.
3. Logger formats entry and calls `api.appendLog({ timestamp, level, message, meta })`.
4. `api.appendLog` writes to live API backend or mock in-memory/localStorage log buffer representing `data/logs/logfile`.

---

## 4. Verification & Testing Plan

1. **Vitest Unit & Integration Tests**:
   - `src/services/__tests__/logger.test.ts`: Test log formatting, log levels, `api.appendLog` invocation, and configurable path (`data/logs/logfile`).
   - `src/components/__tests__/ChatView.test.tsx`: Test that `system_message` events containing markdown tables and `###` headings render HTML heading and table nodes.
2. **Build Verification**:
   - `npm run test` must pass all tests cleanly.
   - `npm run build` must compile clean TypeScript with 0 errors.
