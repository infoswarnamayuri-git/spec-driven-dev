import { defineConfig } from "cf/config";

export default defineConfig({
  worker: {
    name: "spec-driven-dev-docs",
    compatibilityDate: "2026-12-16",
    assets: {
      htmlHandling: "auto-trailing-slash",
      notFoundHandling: "404-page",
    },
    domains: ["spec-driven-dev.bredgetech.com"],
    workersDev: false,
    previewUrls: false,
    observability: {
      enabled: true,
      traces: {
        enabled: true,
      },
    },
  },
});
