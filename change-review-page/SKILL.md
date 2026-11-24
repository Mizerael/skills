---
name: change-review-page
description:
  Turn code diffs into a local pull-request-style review page with inline
  rationale comments anchored to changed lines. Use for reviewing agent work or
  patches, not general website development.
metadata:
  short-description: Explain code changes inline in a unified diff
---

# Change Review Page

Create a self-contained HTML page that presents a patch in GitHub
pull-request-style unified diff form and explains intent with inline comment
cards anchored directly below the relevant changed lines.

## Prepare the review

- Read the diff with surrounding code and task context. Preserve every hunk,
source line, and their original order.
- Write concise rationale in the conversation language. Anchor each rationale
to the specific added or removed line it explains; do not add a rationale
sidebar, block introduction, or detached explanation section.
- If intent is unclear, state the open question in an inline comment rather
than guessing.
- Use [the input format](references/input-format.md). Every diff block must
include at least one `line_notes` entry, and each entry must point to an added
or removed source line. The index is one-based into `diff_lines`, including
hunk headers.
- Localize every visible page label and rationale in the conversation language.
Preserve source code, identifiers, and existing code comments verbatim.

## Render the review

1. Prepare a manifest using the schema in [the input format](references/input-format.md).
2. Render it with `scripts/render_review_page.py`. The output uses one code
column, old and new line-number gutters, conventional `+`/`-` signs, and
colored additions/removals. Each rationale appears in a white bordered thread
card directly below its anchored line, on the same diff-color background. The
card header identifies the localized comment-on-line label and `R`/`L` source
line; its native open `<details>` control collapses the thread. The author is
`Codex`. Each line permalink targets its comment, and each comment permalink
returns to its line. Do not add simulated replies or other inactive controls.
3. Open the HTML locally and inspect that line numbers continue correctly
across hunks, comments point to the intended lines, all diff lines remain in
source order, and the layout works on narrow screens.
4. Give the user the HTML path and a short description of the reviewed files.
Do not apply or merge reviewed changes unless separately asked.

The generator uses Python's standard library to produce one offline HTML file.
Keep Python for static generation; no frontend build toolchain is needed for
this use case.
