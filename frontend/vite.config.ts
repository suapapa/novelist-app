import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { copilotKitPlugin } from "./vite-plugins/copilotkit";

export default defineConfig({
  plugins: [react(), copilotKitPlugin()],
  server: {
    port: 5173,
    proxy: {
      // Proxy REST to FastAPI, but leave /api/copilotkit for the Vite plugin.
      "^/api/(?!copilotkit)": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
      },
    },
  },
});
