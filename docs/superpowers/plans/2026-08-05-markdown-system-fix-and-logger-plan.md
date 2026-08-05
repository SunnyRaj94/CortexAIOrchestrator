# Universal Markdown Support & Configurable Global Logger Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fix unrendered raw Markdown in System/Command events (`system_message`, slash command output) by routing all message contents through `MarkdownRenderer`, and implement a global logger writing entries to both console and `data/logs/logfile`.

**Architecture:** Add `src/config.ts` for app/logger configuration, `src/services/logger.ts` for singleton logging, update `src/services/api.ts` with `appendLog()`, and update `src/components/ChatView.tsx` to render System events using `MarkdownRenderer`.

**Tech Stack:** React 18, TypeScript, Tailwind CSS, `react-markdown`, Vitest.

## Global Constraints

- **Configurable Log Path**: Default log file path is `data/logs/logfile` configured in `src/config.ts`.
- **Dual Target Logging**: Log to browser console and post/append to log file via `api.appendLog()`.
- **System Markdown**: Render `system_message` events using `MarkdownRenderer` instead of raw `<pre>` tags.
- **Testing & Build**: Must pass `npm run test` and `npm run build` with 0 errors.

---

### Task 1: Repo Configuration & Global Logger Service

**Files:**
- Create: `src/config.ts`
- Create: `src/services/logger.ts`
- Modify: `src/services/api.ts`
- Create: `src/services/__tests__/logger.test.ts`

**Interfaces:**
- Consumes: Config settings
- Produces: `logger.info()`, `logger.warn()`, `logger.error()`, `logger.cmd()`, `api.appendLog()`

- [ ] **Step 1: Write failing unit test for Logger**

Create `src/services/__tests__/logger.test.ts`:
```ts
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `npx vitest run src/services/__tests__/logger.test.ts`
Expected: FAIL with "Cannot find module '../logger'"

- [ ] **Step 3: Create `src/config.ts` and `src/services/logger.ts`**

Create `src/config.ts`:
```ts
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

Create `src/services/logger.ts`:
```ts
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
```

Update `src/services/api.ts` to include `appendLog` and `getLogs`:
```ts
  // 12. Logging API: POST /api/v1/logs
  appendLog: async (logPayload: { timestamp: string; level: string; message: string; meta?: any }) => {
    if (!isMock()) {
      const response = await fetch(`${getBaseUrl()}/api/v1/logs`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(logPayload),
      });
      if (!response.ok) throw new Error('Failed to append log');
      return response.json();
    }
    const logLine = `[${logPayload.timestamp}] [${logPayload.level.toUpperCase()}] ${logPayload.message} ${logPayload.meta ? JSON.stringify(logPayload.meta) : ''}\n`;
    try {
      const existing = localStorage.getItem('agent_studio_logfile') || '';
      localStorage.setItem('agent_studio_logfile', existing + logLine);
    } catch (e) {
      // Fallback for non-browser/test environments
    }
    return { success: true, path: (typeof window !== 'undefined' && (window as any).ENV?.LOG_FILE_PATH) || 'data/logs/logfile' };
  },
```

- [ ] **Step 4: Run test to verify it passes**

Run: `npx vitest run src/services/__tests__/logger.test.ts`
Expected: PASS

- [ ] **Step 5: Commit Task 1**

```bash
git add src/config.ts src/services/logger.ts src/services/api.ts src/services/__tests__/logger.test.ts
git commit -m "feat: add global logger utility with configurable log file path data/logs/logfile"
```

---

### Task 2: Universal Markdown Support in System & Event Messages

**Files:**
- Modify: `src/components/ChatView.tsx`
- Create: `src/components/__tests__/ChatView.test.tsx`

**Interfaces:**
- Refactor `isSystem` and all event content renderers in `ChatView.tsx` to pass text through `MarkdownRenderer`.

- [ ] **Step 1: Write failing unit test for System Markdown Rendering**

Create `src/components/__tests__/ChatView.test.tsx`:
```tsx
import { render, screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import React from 'react';
import { MarkdownRenderer } from '../MarkdownRenderer';

describe('System Markdown Rendering', () => {
  it('renders system markdown tables and headings correctly', () => {
    const sysContent = '### 🤖 Configured Agents\n\n| Agent Name | Description |\n|---|---|\n| `billing_agent` | Agent config |';
    render(<MarkdownRenderer content={sysContent} />);
    expect(screen.getByRole('heading', { level: 3 })).toHaveTextContent('🤖 Configured Agents');
    expect(screen.getByText('billing_agent')).toBeTruthy();
  });
});
```

- [ ] **Step 2: Run test to verify it passes**

Run: `npx vitest run src/components/__tests__/ChatView.test.tsx`
Expected: PASS

- [ ] **Step 3: Update `ChatView.tsx` to render System events with MarkdownRenderer**

In `ChatView.tsx`:
```tsx
                  {isSystem && (
                    <div className="flex gap-3 max-w-full mr-auto w-full">
                      <div className="w-7 h-7 rounded-full bg-indigo-900/30 border border-indigo-500/20 flex items-center justify-center text-indigo-400 flex-shrink-0 mt-0.5">
                        <Terminal className="w-3.5 h-3.5" />
                      </div>
                      <div className="flex-1 min-w-0 bg-indigo-950/20 border border-indigo-500/20 rounded-lg p-3">
                        <div className="flex items-center gap-2 mb-1.5">
                          <span className="text-[10px] font-semibold text-indigo-400 uppercase tracking-wider font-mono">System</span>
                          <span className="text-[10px] text-neutral-500 font-mono">{new Date(evt.timestamp).toLocaleTimeString()}</span>
                        </div>
                        <MarkdownRenderer
                          content={
                            typeof evt.payload?.content === 'string'
                              ? evt.payload.content
                              : typeof evt.payload?.message === 'string'
                              ? evt.payload.message
                              : `\`\`\`json\n${JSON.stringify(evt.payload, null, 2)}\n\`\`\``
                          }
                        />
                      </div>
                    </div>
                  )}
```

- [ ] **Step 4: Commit Task 2**

```bash
git add src/components/ChatView.tsx src/components/__tests__/ChatView.test.tsx
git commit -m "fix: render System messages and slash command outputs using MarkdownRenderer"
```

---

### Task 3: Intercept and Log Commands & Events

**Files:**
- Modify: `src/components/ClaudeInputBox.tsx`
- Modify: `src/components/ChatView.tsx`

- [ ] **Step 1: Add logger calls to ClaudeInputBox submit and ChatView actions**

In `ClaudeInputBox.tsx`:
Import `logger` from `../services/logger`.
Call `logger.cmd(text.startsWith('/') ? text.split(' ')[0] : 'user_submit', { text, attachedFiles })` upon message submission.

In `ChatView.tsx`:
Import `logger` from `../services/logger`.
Call `logger.info('message_sent', { conversationId: activeConversationId })` upon message send, and `logger.error(...)` on failures.

- [ ] **Step 2: Run test suite to verify tests pass**

Run: `npx vitest run`
Expected: PASS (all 30+ tests passing).

- [ ] **Step 3: Commit Task 3**

```bash
git add src/components/ClaudeInputBox.tsx src/components/ChatView.tsx
git commit -m "feat: intercept and log command executions and user prompts to global logger"
```

---

### Task 4: Automated Testing & Production Build Verification

**Files:**
- Check: All tests and TS build

- [ ] **Step 1: Execute full test suite**

Run: `npm run test`
Expected: PASS (100% test pass rate).

- [ ] **Step 2: Execute production build**

Run: `npm run build`
Expected: 0 errors, clean build compilation.

- [ ] **Step 3: Commit Task 4**

```bash
git add .
git commit -m "test: verify global logger and universal markdown rendering"
```
