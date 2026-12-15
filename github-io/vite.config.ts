import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Relative, so one build is served at a domain root (cadbuildr--chess.cadbuildr.io)
// or under a path (https://cadbuildr.github.io/chess/).
export default defineConfig({
  base: './',
  plugins: [react()],
})
