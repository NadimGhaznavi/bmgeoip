# UC-GITHUB-PAGES · Find a published guide

[Project scenarios](../README.md) · [bmforge-github-pages](../../../.agents/skills/bmforge-github-pages/references/specification.md) `__SPEC_VERSION__` · [Pin](../../../.agents/bmforge/lock.json)

**Starter · unverified.** Confirm the project goal and record the decision before treating it as approved.

## Use case

A reader follows a project link to a guide and can return to the home page. Missing assets or dead navigation block acceptance.

[Analysis](#analysis) · [Design](#design) · [Artifacts](#artifacts) · [Acceptance](#acceptance)

## Analysis

The project supplies its content and identity. The site connects guides and provides consistent navigation.

## Design

The project supplies its title, subtitle, logo and guides. The `bmtheme` single layout renders the masthead, language links and responsive author profile. Apply the site base path once. Separate source review from authorized publication.

**Pinned references only** — [`_config.yml`](../../../.agents/skills/bmforge-github-pages/assets/_config.yml) · [`jekyll-gh-pages.yml`](../../../.agents/skills/bmforge-github-pages/assets/jekyll-gh-pages.yml)

## Acceptance

Follow a homepage button to a guide and return. Check for one branded header, readable phone navigation and the correct project path. Where translations exist, follow a language link and return to the localized homepage. Record live publication checks separately.

**Evidence** — Not run. Link tests and record the revision and observed results.

## Artifacts

Link site configuration, entry page, guide, workflow and link checks.
