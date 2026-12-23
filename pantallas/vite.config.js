import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// Mientras se trabaja en la compu, los pedidos a «/api» pasan por Vite
// y Vite se los lleva a la API publicada en Render. Así el navegador
// cree que todo viene del mismo lugar y no hace falta abrir la API (CORS)
// a localhost. Cuando se publique en Cloudflare, se usa VITE_API_URL.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': {
        target: 'https://aulaposible.onrender.com',
        changeOrigin: true,
        rewrite: (ruta) => ruta.replace(/^\/api/, ''),
      },
    },
  },
})
