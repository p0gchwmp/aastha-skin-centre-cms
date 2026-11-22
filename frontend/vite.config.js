import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import path from "node:path";
import { fileURLToPath } from "node:url";

const frontendRoot = path.dirname(fileURLToPath(import.meta.url));

export default defineConfig({
  // Django serves entries beneath STATIC_URL/ui, including hashed review entries.
  base: "./",
  plugins: [react()],
  build: {
    outDir: path.resolve(frontendRoot, "../home/static/ui"),
    emptyOutDir: true,
    sourcemap: false,
    cssCodeSplit: false,
    rollupOptions: {
      input: {
        "studio-v4": path.resolve(frontendRoot, "src/studio-v4.js"),
        "studio-v4-premium": path.resolve(frontendRoot, "src/studio-v4-premium.js"),
        "studio-v3": path.resolve(frontendRoot, "src/studio-v3.js"),
        "studio": path.resolve(frontendRoot, "src/studio.js"),
        "flagship": path.resolve(frontendRoot, "src/flagship.js"),
        "flagship-rich": path.resolve(frontendRoot, "src/flagship-rich.js"),
        "care-edition": path.resolve(frontendRoot, "src/care-edition.js"),
        "complete": path.resolve(frontendRoot, "src/complete.js"),
        "motion-runtime": path.resolve(frontendRoot, "src/motion-runtime.js"),
        "kokonut-explore": path.resolve(frontendRoot, "src/kokonut-explore.jsx"),
        "bklit-insights": path.resolve(frontendRoot, "src/bklit-insights.jsx"),
      },
      output: {
        entryFileNames: "[name].js",
        chunkFileNames: "chunks/[name]-[hash].js",
        assetFileNames: "assets/[name]-[hash][extname]",
      },
    },
  },
});
