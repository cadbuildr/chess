import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Served from https://cadbuildr.github.io/chess/ on GitHub Pages. The dev server
// therefore serves at http://localhost:5173/chess/.
export default defineConfig({
  base: '/chess/',
  plugins: [react()],
})
