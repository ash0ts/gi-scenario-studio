import { defineConfig } from "@playwright/test";

const origin = "http://127.0.0.1:4420";
export default defineConfig({
  testDir: "./tests",
  testMatch: "**/*.e2e.ts",
  outputDir: "../../dist/cedar-tests",
  use: { baseURL: origin, viewport: { width: 1440, height: 900 }, serviceWorkers: "block" },
  webServer: {
    command: "./node_modules/.bin/vite preview --host 127.0.0.1 --port 4420 --strictPort",
    url: origin,
    reuseExistingServer: false,
  },
});
