/**
 * Test setup file for Vitest
 */

import { vi } from 'vitest';
// Note: @testing-library/jest-dom temporarily disabled due to ESM dependency conflicts
// Property tests use standard Vitest matchers instead

// Mock CSS imports
vi.mock('*.css', () => ({}));
vi.mock('*.scss', () => ({}));

// Mock window.matchMedia
Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: (query: string) => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: () => {},
    removeListener: () => {},
    addEventListener: () => {},
    removeEventListener: () => {},
    dispatchEvent: () => true,
  }),
});
