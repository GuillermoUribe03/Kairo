import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// mode "pages": build para GitHub Pages (base /kairo/ y solo snapshot).
export default defineConfig(({ mode }) => ({
  plugins: [react()],
  base: mode === "pages" ? "/kairo/" : "/",
  server: { proxy: { "/api": "http://localhost:8000" } },
}));
