# Technical diagrams

## Pick the question

| View | Start from | What to verify |
| --- | --- | --- |
| System architecture | `architecture.svg` | Scope, ownership, dependencies and what actually runs |
| Component | `architecture.svg` | One boundary, responsibilities, public interfaces and real callers |
| Deployment | `architecture.svg` | Name each host, pod or service boundary and place each deployed process inside it. Draw only verified endpoints. |
| Data flow | `data-flow.svg` | Producer, payload, protocol, consumer and return path |
| Activity | `activity.svg` | Entry, actions, decision question, labelled alternatives and terminal outcomes |
| Sequence | `sequence.svg` | Named lifelines, messages in time order, dispatch and reply |

Keep an evidence list with the review. For example, the ZeroMQ technical
contract requires a malformed request to receive an error without invoking the
handler. Trace the invalid branch from reception to reply and check that no
arrow from it reaches dispatch. A happy-path sequence may omit that branch
when its title or description makes its scope explicit.

## Edit the foreground

Use plain UTF-8 SVG. Copy a template from `assets/bear-and-moose/templates/`.
Open the composed output for visual review. The small source file relies on
the frame for colours, icons, markers and typography.

- Retain the SVG and XLink namespaces, `viewBox="0 0 1536 1024"` and `xml:lang`.
  Supply one plain-text `title` for the view and one plain-text `desc` explaining
  the system or outcome. The composer adds the project name to the accessible
  title. Escape XML characters in labels.
- Use named groups, shapes, paths, `text` and `tspan`. Use unique descriptive
  IDs. Reuse icons with `<use xlink:href="#server" x="80" y="240" width="64" height="64"/>`.
  Available symbols are `person`, `agent`, `book`, `code`, `server` and `message`.
- Use `group` for a named boundary, `internal` for a component and `external`
  for an outside participant. Show membership through placement and wording.
  Use `divider` for an unconnected separator or lifeline.
- Use `link` for a solid directed path and `return` for a dashed reply.
  Draw from source to destination. Give distinct requests and replies their
  own paths. Label messages or verbs with `label`, descriptions with `note`
  and exceptional outcomes with `accent`. Default text is a node title.
- Prefer horizontal and vertical segments with rounded bends. Leave a small
  gap at component outlines. Avoid crossings and shared arrowheads where
  the reader could confuse the source. Separate control and runtime concerns.
- Use only local template elements and attributes accepted by the helper.
  The frame owns styling. Omit scripts, event handlers, foreign objects,
  external links, rasterized labels and inline styles. Keep groups in paint
  order with the boundary first. Do not paste unreviewed SVG into a template.

## Review the output

Run the composition command in `references/specification.md`. Inspect the
standalone SVG offline at 1536 and 768 pixels wide, then at its real display
width. If the host page is small, make the full diagram reachable and provide
a readable text summary. Check all text, line ends, contrast, translations
and the accessible description. An image embedded with Markdown also needs
alt text describing the conclusion. For an update, compare both the source
diff and the rendered views. Record unresolved facts or untested conditions.
