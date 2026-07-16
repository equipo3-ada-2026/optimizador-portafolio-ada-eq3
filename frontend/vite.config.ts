import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// En desarrollo, /api se redirige al backend FastAPI (localhost:8000).
// En producción se usa VITE_API_URL (host del backend desplegado).
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': { target: 'http://localhost:8000', changeOrigin: true },
    },
  },
  // base relativa: permite servir desde GitHub Pages en un subdirectorio
  base: './',
})
