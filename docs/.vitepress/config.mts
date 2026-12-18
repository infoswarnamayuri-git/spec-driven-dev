import { defineConfig } from "vitepress";

const REPO_URL = "https://github.com/sasi86/spec-driven-dev";

export default defineConfig({
  lang: "en-US",
  title: "Spec-Driven Development",
  description:
    "Gated 4-stage Agent Skills plugin turning rough ideas into traced PRDs, ADRs, standards, and TDD-verified code.",
  cleanUrls: true,
  lastUpdated: true,

  head: [
    ["link", { rel: "icon", type: "image/svg+xml", href: "/logo.svg" }],
    ["meta", { property: "og:type", content: "website" }],
    ["meta", { property: "og:url", content: "https://spec-driven-dev.bredgetech.com/" }],
  ],

  markdown: {
    config(md) {
      const defaultLinkOpen =
        md.renderer.rules.link_open ||
        ((tokens, idx, options, _env, self) =>
          self.renderToken(tokens, idx, options));

      md.renderer.rules.link_open = (tokens, idx, options, env, self) => {
        const hrefIndex = tokens[idx].attrIndex("href");
        if (hrefIndex >= 0) {
          const href = tokens[idx].attrs![hrefIndex][1];
          // Rewrite repo-relative ../../skills/* links so GitHub browsing stays intact while docs site links to GitHub source.
          const match = href.match(/^(?:\.\.\/)+skills\/(.+)$/);
          if (match) {
            tokens[idx].attrs![hrefIndex][1] = `${REPO_URL}/blob/main/skills/${match[1]}`;
            tokens[idx].attrSet("target", "_blank");
            tokens[idx].attrSet("rel", "noreferrer");
          }
        }
        return defaultLinkOpen(tokens, idx, options, env, self);
      };
    },
  },

  themeConfig: {
    logo: "/logo.svg",
    siteTitle: "spec-driven-dev",

    search: {
      provider: "local",
    },

    nav: [
      { text: "Getting Started", link: "/getting-started" },
      { text: "Workflow", link: "/workflow" },
      { text: "Skills", link: "/skills" },
      { text: "Installation", link: "/harnesses" },
    ],

    sidebar: [
      {
        text: "Guide",
        items: [
          { text: "Getting Started", link: "/getting-started" },
          { text: "Workflow & Quality Gates", link: "/workflow" },
          { text: "Installation & Host Setup", link: "/harnesses" },
          { text: "Skills Overview", link: "/skills" },
        ],
      },
      {
        text: "Skills Reference",
        items: [
          { text: "/spec-status", link: "/skills/spec-status" },
          { text: "/grill-my-idea", link: "/skills/grill-my-idea" },
          { text: "/generate-prd", link: "/skills/generate-prd" },
          { text: "/architecture-and-standards", link: "/skills/architecture-and-standards" },
          { text: "/implement-milestone", link: "/skills/implement-milestone" },
          { text: "/code-review", link: "/skills/code-review" },
        ],
      },
    ],

    socialLinks: [{ icon: "github", link: REPO_URL }],

    editLink: {
      pattern: `${REPO_URL}/edit/main/docs/:path`,
      text: "Edit this page on GitHub",
    },

    footer: {
      message: "Released under the MIT License.",
      copyright: "Spec-Driven Development (spec-driven-dev)",
    },
  },
});
