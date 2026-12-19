import { fileURLToPath } from "node:url";
import { defineConfig } from "vitest/config";
process.env.TZ = "UTC";
export default defineConfig({
  resolve: { alias: {
    "@": fileURLToPath(new URL("./src", import.meta.url)),
    // Match Next's React Server Components marker in the server test runtime only.
    "server-only": fileURLToPath(new URL("./node_modules/next/dist/compiled/server-only/empty.js", import.meta.url)),
  } },
  test: { maxWorkers: 1, environment: "jsdom", setupFiles: ["./tests/setup.ts"], include: ["tests/unit/**/*.test.{ts,tsx}", "tests/architecture/**/*.test.mjs", "tests/integration/**/*.test.{ts,mjs}"], hookTimeout: 30000, testTimeout: 20000, passWithNoTests: false },
});
