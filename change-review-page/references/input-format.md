# Review manifest format

Use a UTF-8 JSON object. `language` sets the page's `lang` attribute. Localize
every visible label and every rationale note in that language.

```json
{
  "title": "Calendar selection persistence",
  "language": "en",
  "summary": "Persist enabled calendars and the current event target.",
  "labels": {
    "open_file": "Open inline comment",
    "return_to_line": "Return to changed line",
    "empty": "",
    "navigation": "Changed files",
    "old_line": "Old line",
    "new_line": "New line",
    "comment_on_line": "Comment on line"
  },
  "changes": [
    {
      "file": "internal/tui/calendar_state.go",
      "blocks": [
        {
          "id": "persist-selection",
          "diff_lines": [
            "@@ -10,1 +10,2 @@",
            " func loadState(path string) error {",
            "+\treturn saveSelection(path, selection)",
            " }"
          ],
          "line_notes": [
            {
              "line": 3,
              "text": "Persist the reconciled selection so the next launch restores the user's calendar choices."
            }
          ]
        }
      ]
    }
  ]
}
```

Each `changes[]` item has a `file` path and one or more `blocks`. A block
contains an optional `id`, the verbatim unified-diff `diff_lines`, and mandatory
non-empty `line_notes`. A note's `line` is a one-based index into `diff_lines`,
counting hunk headers. It must point to a `+` or `-` code line, never context
or metadata. Use one rationale note per anchored line; keep its text concise
and explain intent, behavior, or an open question. Do not add block-level
purpose text: rationale belongs in inline cards directly below changed lines.

The renderer displays each rationale in a white, bordered comment thread
beneath its changed line, on the same green or red diff background. Its native
`<details open>` control collapses the thread. The header combines the
localized `comment_on_line` label with `R` and the added line number, or `L`
and the removed line number. The author label is `Codex`. The line permalink
opens the comment and the comment permalink returns to the changed row; do not
add simulated reply, resolve, reaction, or timestamp controls.

Include all changed and context lines from each selected hunk. Keep hunk order
and line order exactly as in the source diff. Separate blocks only where
convenient for file presentation; the renderer does not reorder rows. The page
presents every source diff row in one unified code column with old/new number
gutters and visible `+`/`-` markers. HTML escaping is applied to source text,
paths, labels, and notes. The output is self-contained and makes no network
requests.
