import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    // During development, requests to /api/... are forwarded to the FastAPI
    // backend. The React code can then simply call fetch('/api/companies')
    // without knowing the backend's address.
    proxy: {
      '/api': 'http://127.0.0.1:8000',
    },
  },
})
