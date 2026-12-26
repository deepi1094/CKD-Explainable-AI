import { fileURLToPath } from "node:url";
import react from "@vitejs/plugin-react";
import { viteSingleFile } from "vite-plugin-singlefile";
import { defineConfig } from "vitest/config";

// One self-contained HTML file: FastAPI, Streamlit and any static host can all serve it.
export default defineConfig({
  plugins: [react(), viteSingleFile()],
  resolve: {
    alias: { "@artifacts": fileURLToPath(new URL("../artifacts", import.meta.url)) },
  },
  server: { fs: { allow: [".."] } },
  build: { outDir: "../dashboard/static", emptyOutDir: true },
  test: { environment: "jsdom" },
});
