/// <reference types="vitest/config" />
import path from "node:path";

import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// Backend URL for the dev proxy; defaults to the compose service / local uvicorn.
const API_TARGET = process.env.VITE_API_PROXY_TARGET ?? "http://localhost:8000";

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: API_TARGET,
        changeOrigin: true,
      },
    },
  },
  test: {
    globals: true,
    environment: "jsdom",
    setupFiles: "./src/test/setup.ts",
    css: true,
    // Vitest owns src/ unit tests; Playwright owns e2e/ (its *.spec.ts import
    // @playwright/test, which must not run under vitest).
    include: ["src/**/*.{test,spec}.{ts,tsx}"],
  },
});
