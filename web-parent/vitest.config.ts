import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';
import path from 'path';

export default defineConfig({
  plugins: [react()],
  test: {
    globals: true,
    environment: 'happy-dom', // Switch from jsdom to happy-dom to avoid CSS parsing issues
    setupFiles: './src/test/setup.ts',
    css: false, // Disable CSS processing completely to avoid ESM issues
    pool: 'vmThreads',
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
});
