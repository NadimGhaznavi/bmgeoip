---
title: Static Graphics and Diagrams
lang: en
locale: en-US
language_name: English
translation_key: bmforge-component-graphics
component_id: "bmforge.graphics"
spec_version: "0.1.0"
spec_status: "draft"
---

**`{{ page.component_id }}` · {{ page.spec_version }} · {{ page.spec_status }}**

Select `bmforge-graphics` to give technical diagrams a consistent Bear & Moose
identity. The project supplies its logo and decides what the diagram says.
The skill supplies the landscape, typography, symbols, line styles and page layout.

![A human approves the design. The agent uses pinned skills to build code and tests. Only the application code goes into production.]({{ '/pages/images/graphics-architecture.svg' | relative_url }})

## Scope and ownership

Use this optional skill for static architecture, component, deployment, data
flow, activity and sequence diagrams. It also guides logo and illustration
work. It has no component prerequisites. Interactive charts, maps and graphs
belong to `bmforge-visualization`. Site setup belongs to `bmforge-github-pages`.

Selecting the skill installs a versioned snapshot. Creating or revising
project artwork requires a request for that work. Preserve existing diagrams
outside the request. Keep the editable source and published graphics in the
consuming project. Publication and deployment require separate authorization.

## Required contract

1. **Establish the facts.** Identify the audience, view and source revision.
   For current behaviour, trace the relevant code, configuration or deployment
   manifests. For a design, use the approved requirements and label proposals.
   Record the source paths and the meaning of each arrow in the review.
   Resolve conflicting evidence before drawing the affected relationship.
2. **Apply the visual identity.** Use the pinned landscape unchanged, with the
   project's own logo at top left. Keep the bear, moose and ridge visible.
   The orange rule separates the logo from the project name and view title.
   Use orange outlines for internal components, grey for external participants,
   white arrows and silver secondary labels. Name boundaries in text.
3. **Choose the view.** Show ownership in architecture views, named payloads in
   flows, outcomes in activities and message order in sequences. Split dense
   diagrams into focused views. Never infer a reverse connection from proximity.
4. **Compose SVG.** Keep technical labels as text and relationships as vector
   paths. Generate decorative art separately. Retain the source SVG, embed the
   approved artwork in the output and keep both free of remote dependencies.
5. **Review the render.** Check every relationship, label and endpoint against
   the evidence. Verify the image at its intended reading width. Record what
   passed, any unresolved questions and checks that could not run.

## Bear & Moose asset package

The installed paths below are relative to `.agents/skills/bmforge-graphics/`.
The manager supplies `references/specification.md` from this page. All files
participate in the existing skill fingerprint, including binary artwork.

| Installed resource | Use |
| --- | --- |
| `references/visual-identity.md` | Colour roles, layout, logo and illustration rules |
| `references/diagram-conventions.md` | View selection, source format, editing and review |
| `assets/bear-and-moose/background.png` | Text-free 1536 × 1024 master including the footer scenery |
| `assets/bear-and-moose/header.svg` | SVG frame, logo slot, title, shared styles and arrow marker |
| `assets/bear-and-moose/palette.json` and `icons/symbols.svg` in that directory | Colour values and reusable line icons |
| `assets/bear-and-moose/templates/` | Editable architecture, data flow, activity and sequence foregrounds |
| `examples/llamasrv-architecture.webp` | Original visual reference supplied by the project owner |
| `examples/system-architecture.svg` and `examples/data-flow.svg` | Completed examples from this page |
| `scripts/compose.py` | Offline authoring helper that embeds the frame, artwork and foreground |

The LlamaSrv reference establishes the visual direction. Its logo, labels
and topology belong to that example. The shared landscape was generated from
that reference without its application content. The footer is part of the
landscape, so it cannot drift independently between projects.

## Compose a diagram

From the consuming repository root, copy the relevant template once to an
application-owned source directory. For example, with an existing PNG logo
and `pages/images/` directory, start a new architecture view with these commands.

```sh
skill=.agents/skills/bmforge-graphics
mkdir -p diagrams
cp -n "$skill/assets/bear-and-moose/templates/architecture.svg" diagrams/architecture.en.svg
```

Edit the copy. Replace the sample title, description, components, icons and
connections with verified project content. Set `xml:lang` and use the real
project name and logo path. Then compose the standalone file.

```sh
python3 "$skill/scripts/compose.py" diagrams/architecture.en.svg \
    --project "MyProject" --logo pages/images/logo.png \
    --output pages/images/architecture.en.svg
```

The destination must be new. For updates, render to a fresh preview path,
compare it to the published version and replace only the intended file after
review. Link a Pages image with meaningful alt text and `relative_url`.
For translations, preserve the topology, translate the labels, title,
description and alt text, and check the resulting line lengths. Export a PNG
or WebP from the finished SVG only when needed, at 1536 × 1024 or a larger
3:2 size. Preserve the editable source.

## Worked example

The ZeroMQ contract specifies one reply per request. A valid envelope reaches
the application handler. An invalid envelope receives a structured error
without dispatch. These are two outcomes of one exchange.

![The client sends JSON to ZMQServer. It calls the handler only for a valid request and returns one result or error to the client.]({{ '/pages/images/graphics-data-flow.svg' | relative_url }})

The corresponding `activity.svg` template makes the rejection branch explicit.
The `sequence.svg` template follows the valid exchange from top to bottom.
Check the scenario against `pages/component-zmq-contract.md` in BMForge.

## Approved runtime modules

None. These are static documentation assets. The authoring helper uses only
Python 3.9+ standard library modules `argparse`, `base64`, `pathlib` and
`xml.etree.ElementTree`. The finished SVG needs no Python, external font,
JavaScript, image service or BMForge installation.

## Traceability

The SVG frame carries `BMFORGE_COMPONENT {"id":"bmforge.graphics","spec_version":"0.1.0"}`
in `metadata`. The project lock records the pinned source revision and bundle
hash. Keep the specific application revision and evidence with the diagram
change. The static asset has no owning application Python module.

## Acceptance checks

| Check | Passing result |
| --- | --- |
| Installation | Explicit selection works for new and existing projects. Attachment alone leaves the application, agent instructions and website intact. |
| Integrity | A missing required asset stops installation before writes. Local edits fail `verify`. Changed upstream art reports an available update without changing the pin. |
| Content | Every component, boundary, arrow direction, protocol, condition and label agrees with its cited source. No sample names survive accidentally. |
| Layout | At native size and a 768 px preview, labels fit, connectors avoid text, arrows reach the intended endpoints and the logo and footer remain clear. |
| Legibility | Text contrast is at least 4.5:1 and meaningful lines at least 3:1 against their surroundings. Meaning survives loss of colour. |
| Portability | The SVG parses, IDs are unique, references resolve locally, title and description describe the view and the image renders offline outside the repository. |
| Maintenance | Changing a label leaves the embedded brand artwork unchanged. A rerun with identical inputs produces the same SVG in the same environment. |
| Delivery | Supply editable source, standalone output, alt text and the check results. For a logo or illustration, apply the relevant identity, provenance and render checks. |

A successful composition checks structure only. A reviewer still needs to
verify meaning, rendering and the actual site layout.
