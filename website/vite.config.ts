import { defineConfig } from "vite";

// SITE_BASE is the path the host serves the site under; Codex sets it at deploy time.
const base = process.env.SITE_BASE ?? "./";
// Hosts serve 404.html at any depth, where a relative link resolves to the missing folder, so its home link
// is SITE_BASE when that is absolute and the server root otherwise.
const home = /^(\/|https?:\/\/)/.test(base) ? base.replace(/\/?$/, "/") : "/";

export default defineConfig({
  base,
  plugins: [{ name: "absolute-404-home", transformIndexHtml: (html) => html.replaceAll("%SITE_HOME%", home) }],
  build: { outDir: "dist", emptyOutDir: true, assetsInlineLimit: 0, rollupOptions: { input: { main: "index.html", notfound: "404.html" } } },
});
