import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// In development the website runs on :5173 and passes /api to the API on :3000,
// so both look like one site to the browser and the login cookie just works.
export default defineConfig({
  plugins: [react()],
  server: { proxy: { "/api": "http://127.0.0.1:3000" } },
  preview: { proxy: { "/api": "http://127.0.0.1:3000" } },
});
