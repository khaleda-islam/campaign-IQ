import react from "@vitejs/plugin-react";
import { fileURLToPath } from "node:url";
import { defineConfig } from "vitest/config";

const frontendRoot = fileURLToPath(new URL("./src/frontend", import.meta.url));

export default defineConfig({
  plugins: [react()],
  root: frontendRoot,
  publicDir: false,
  build: {
    outDir: fileURLToPath(new URL("./dist", import.meta.url)),
    emptyOutDir: true,
  },
  test: {
    environment: "jsdom",
    include: ["../tests/frontend/**/*.{test,spec}.{ts,tsx}"],
  },
});
