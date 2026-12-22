import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  // IMPORTANT: src/main.jsx imports the app from ../frontend/src, so module
  // resolution would otherwise load a SECOND React/router from
  // frontend/node_modules while react-dom comes from the root node_modules.
  // That duplicate React instance is what caused "Invalid hook call" and
  // "Cannot read properties of null (reading 'useRef')" in <BrowserRouter>.
  // Dedupe forces a single copy of each of these packages from the project root.
  resolve: {
    dedupe: ['react', 'react-dom', 'react-router', 'react-router-dom'],
  },
})
