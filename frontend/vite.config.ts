import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    watch: {
      usePolling: true,
      interval: 1000,               // ← ждём секунду между проверками
      ignored: ['**/node_modules/**'] // ← не тратим время на их проверку
    },
    hmr: {
      host: 'localhost'            // ← важно для HMR соединения
    }
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src')
    }
  }
})
