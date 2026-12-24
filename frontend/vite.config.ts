import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// Same-origin SPA. In development the dev server proxies /api to the local backend;
// changeOrigin is intentionally not set so the backend sees the browser Origin
// (http://localhost:5173), which it allowlists in development.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    strictPort: true,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
      },
    },
  },
  build: {
    outDir: "dist",
    emptyOutDir: true,
    sourcemap: false,
  },
});
