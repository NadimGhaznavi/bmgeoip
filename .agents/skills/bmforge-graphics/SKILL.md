---
name: bmforge-graphics
description: Create, update or review static Bear & Moose architecture, component, deployment, data flow, activity and sequence diagrams, branded illustrations and project logos. Use for editable SVG documentation and raster exports. Leave interactive application charts and maps to bmforge-visualization.
---

# Bear & Moose graphics

Apply [our Unified Process](references/usdp.md).
Choose the [view](references/usdp/design.md#what-a-picture-says) that resolves the reader’s question before drawing the participants.

Read `references/specification.md`, `references/engineering-contract.md` and
`references/visual-identity.md`. For technical views also read
`references/diagram-conventions.md`. Work from the installed snapshot.
Keep the pinned skill unchanged.

1. Confirm the requested project, view, language and output. Inspect existing
   sources and the actual logo. Respect the implementation authorization gate.
   For a review, report findings without editing.
2. Trace names, ownership and directed relationships to the application or
   approved design. Label proposed behaviour. Surface gaps instead of guessing.
3. Use `examples/llamasrv-architecture.webp` for visual context. For a requested
   logo or illustration, follow the artwork section of the identity guide.
   For diagrams, pick the closest foreground in `assets/bear-and-moose/templates/`.
   Compare `examples/system-architecture.svg` or `examples/data-flow.svg`.
4. Edit a project-owned copy. Run `scripts/compose.py` as documented in the
   specification. Use a fresh output path, the real project logo and the pinned
   landscape. Preserve existing sources and unrelated translations.
5. Render and inspect the result. Apply the acceptance checks, including the
   semantic review. Report sources, changed files, alt text, checks and gaps.
   Do not publish, push, deploy or refresh a pin without authorization.
