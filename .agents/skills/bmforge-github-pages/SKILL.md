---
name: bmforge-github-pages
description: Create or standardize a project's GitHub Pages documentation site using the shared Bear & Moose theme (bmtheme), canonical Jekyll configuration, required project logo, Markdown scaffold and publishing workflow. Use for project website setup, branding, documentation layout or Pages publication. Independent of the application HTTP and Git components.
---

# Project GitHub Pages sites

Apply [our Unified Process](references/usdp.md).
Verify [deployment](references/usdp/deployment.md) by checking what a reader can actually open after publication.

Read `references/specification.md` and `references/engineering-contract.md`.
Use `references/github-pages-publishing.md` for publication and
`references/multilingual-documentation.md` when translations are requested.

- Observe the implementation authorization gate. Installing this skill pins
  instructions and templates; it does not authorize replacing site files,
  publishing, changing DNS or deploying. For an existing site, inspect its
  configuration, content and translations before applying the agreed changes.
- Copy `assets/_config.yml`, `assets/index.md`, `assets/README.md` and
  `assets/jekyll-gh-pages.yml` to the destinations in the specification.
  Use `assets/page.md` only for guides the project needs. Replace every
  placeholder with established project values, quoting YAML scalars correctly.
  Preserve existing content and project-specific settings when adopting the standard.
- Use `NadimGhaznavi/bmtheme` and its `single` layout. Set the title,
  subtitle and author profile. Keep the layout, responsive sidebar,
  landscape and language links in the theme. Remove superseded theme
  settings on approved adoption. Preserve project content and URLs.
- Set `logo` to the project's own logo under `pages/images/`.
  Check the masthead and favicon. Avoid a repeated homepage logo, title
  or decorative frame. Keep the introduction short and use `{: .btn}`
  for primary links to real guides. Use `relative_url` on site paths.
- Use `index.md` as the documentation entry point, `pages/` for guides and
  `pages/images/` for images. Keep README short with the published website link.
  Use front-matter titles without a duplicate body H1, baseurl-aware internal
  links/images, English metadata and unique stable translation keys. Prepare
  multilingual support now; generate translations only when requested.
- Retain the shared MyCount endpoint with the project's own site identifier.
  Keep hostname, baseurl, repository and logo consistent; exclude the actual
  application source and tooling directories from the site output.
- Keep Jekyll builds on GitHub using the bundled workflow. Do not add a
  Gemfile, local Jekyll requirement or generated `_site/` files. Follow the
  publishing guide for Pages settings, custom domain, CNAME and HTTPS.
- Record `bmforge.github-pages` specification `0.2.0` in the configuration's
  source comment. Run the specification's file checks and report authorized
  deployment checks separately. Update the application's changelog for the change.
