import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // l'API autorise cette adresse précise (CORS) : on refuse de basculer sur un autre port
    strictPort: true,
  },
})
