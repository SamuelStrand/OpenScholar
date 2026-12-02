import { fileURLToPath, URL } from 'node:url'
import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: { alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) } },
  server: {
    proxy: {
      '/api': process.env.OPEN_SCHOLAR_PROXY_TARGET ?? 'http://127.0.0.1:8000',
      '/health': process.env.OPEN_SCHOLAR_PROXY_TARGET ?? 'http://127.0.0.1:8000',
    },
  },
  test: {
    environment: 'jsdom',
    pool: 'threads',
    setupFiles: ['./tests/setup.ts'],
    clearMocks: true,
  },
})
