import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// mode "pages": build para GitHub Pages (base /Kairo/, igual al nombre del repositorio, y solo snapshot).
export default defineConfig(({ mode }) => ({
  plugins: [react()],
  base: mode === "pages" ? "/Kairo/" : "/",
  server: { proxy: { "/api": "http://localhost:8000" } },
}));
