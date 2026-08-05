import { vi } from 'vitest';

if (typeof window !== 'undefined' && !(window as any).ENV) {
  (window as any).ENV = { API_BASE_URL: 'mock' };
}
