#!/usr/bin/env python3
"""Render annotated unified diffs as a self-contained pull-request-style page."""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Any

HUNK_RE = re.compile(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@")
LABEL_KEYS = {
    "open_file",
    "return_to_line",
    "empty",
    "navigation",
    "old_line",
    "new_line",
    "comment_on_line",
}


def fail(message: str) -> None:
    raise ValueError(message)


def validate_manifest(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        fail("Manifest must be a JSON object.")
    for key in ("title", "language"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            fail(f"Manifest needs a non-empty '{key}'.")
    if "summary" in data and not isinstance(data["summary"], str):
        fail("'summary' must be a string.")
    labels = data.get("labels")
    if not isinstance(labels, dict) or not LABEL_KEYS.issubset(labels):
        fail(
            "'labels' must provide localized text for: " + ", ".join(sorted(LABEL_KEYS))
        )
    if not all(
        isinstance(labels[key], str) and (key == "empty" or labels[key].strip())
        for key in LABEL_KEYS
    ):
        fail("Every required label must be a non-empty string.")
    changes = data.get("changes")
    if not isinstance(changes, list) or not changes:
        fail("Manifest needs a non-empty 'changes' list.")
    for file_i, change in enumerate(changes, start=1):
        if (
            not isinstance(change, dict)
            or not isinstance(change.get("file"), str)
            or not change["file"].strip()
        ):
            fail(f"Change {file_i} needs a 'file' path.")
        blocks = change.get("blocks")
        if not isinstance(blocks, list) or not blocks:
            fail(f"Change {file_i} needs a non-empty 'blocks' list.")
        for block_i, block in enumerate(blocks, start=1):
            label = f"Change {file_i}, block {block_i}"
            if not isinstance(block, dict):
                fail(f"{label} must be an object.")
            lines = block.get("diff_lines")
            if (
                not isinstance(lines, list)
                or not lines
                or not all(isinstance(line, str) for line in lines)
            ):
                fail(f"{label} needs a non-empty 'diff_lines' list of strings.")
            notes = block.get("line_notes")
            if not isinstance(notes, list) or not notes:
                fail(f"{label} needs inline 'line_notes' anchored to changed lines.")
            seen: set[int] = set()
            for note in notes:
                if (
                    not isinstance(note, dict)
                    or not isinstance(note.get("line"), int)
                    or isinstance(note.get("line"), bool)
                    or not isinstance(note.get("text"), str)
                    or not note["text"].strip()
                ):
                    fail(f"{label} has an invalid line note.")
                index = note["line"]
                if index < 1 or index > len(lines) or index in seen:
                    fail(
                        f"{label} line note index {index} is out of range or repeated."
                    )
                seen.add(index)
                if not any(
                    row["source_line"] == index and row["kind"] in {"add", "delete"}
                    for row in parse_rows(lines, notes)
                ):
                    fail(
                        f"{label} line note {index} must point to a changed line inside a hunk."
                    )
    return data


def parse_rows(
    diff_lines: list[str], line_notes: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Return each hunk line in original order with old/new line numbers."""
    notes_by_line = {note["line"]: note["text"] for note in line_notes}
    rows: list[dict[str, Any]] = []
    old_number: int | None = None
    new_number: int | None = None
    in_hunk = False
    for index, line in enumerate(diff_lines, start=1):
        hunk = HUNK_RE.match(line)
        if hunk:
            old_number, new_number = int(hunk.group(1)), int(hunk.group(2))
            in_hunk = True
            rows.append(
                {
                    "kind": "hunk",
                    "content": line,
                    "old": None,
                    "new": None,
                    "note": None,
                    "source_line": index,
                }
            )
            continue
        if line.startswith("@@"):
            in_hunk = False
            continue
        if not in_hunk or line.startswith(("\\ No newline",)):
            continue
        if line.startswith(" "):
            kind, content, old, new = "context", line[1:], old_number, new_number
            old_number = old_number + 1 if old_number is not None else None
            new_number = new_number + 1 if new_number is not None else None
        elif line.startswith("-"):
            kind, content, old, new = "delete", line[1:], old_number, None
            old_number = old_number + 1 if old_number is not None else None
        elif line.startswith("+"):
            kind, content, old, new = "add", line[1:], None, new_number
            new_number = new_number + 1 if new_number is not None else None
        else:
            continue
        rows.append(
            {
                "kind": kind,
                "content": content,
                "old": old,
                "new": new,
                "note": notes_by_line.get(index),
                "source_line": index,
            }
        )
    return rows


def safe_id(raw: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "-", raw).strip("-")
    return cleaned or "change"


def render_block(
    file_index: int, block_index: int, block: dict[str, Any], labels: dict[str, str]
) -> str:
    block_id = (
        f"file-{file_index}-block-{block_index}-{safe_id(block.get('id') or 'change')}"
    )
    rows_html: list[str] = []
    for row_i, row in enumerate(
        parse_rows(block["diff_lines"], block["line_notes"]), start=1
    ):
        row_id = f"{block_id}-line-{row_i}"
        if row["kind"] == "hunk":
            rows_html.append(
                f'<div class="hunk-row" id="{row_id}"><span></span><span></span><span></span><code>{html.escape(row["content"])}</code><span></span></div>'
            )
            continue
        comment_id = f"{row_id}-comment"
        old = "" if row["old"] is None else str(row["old"])
        new = "" if row["new"] is None else str(row["new"])
        note = ""
        if row["note"] is not None:
            side, number = (
                ("L", row["old"]) if row["kind"] == "delete" else ("R", row["new"])
            )
            line_label = f"{labels['comment_on_line']} {side}{number}"
            note = (
                f'<div class="comment-row {row["kind"]}"><span class="comment-gutter"></span>'
                f'<details class="comment-thread" id="{comment_id}" open>'
                f"<summary>{html.escape(line_label)}</summary>"
                f'<div class="comment-body"><div class="comment-author">Codex</div>'
                f"<p>{html.escape(row['note'])}</p>"
                f'<a class="permalink" href="#{row_id}" aria-label="{html.escape(labels["return_to_line"], quote=True)}">¶</a></div></details></div>'
            )
        row_target = comment_id if row["note"] is not None else row_id
        rows_html.append(
            f'<div class="diff-row {row["kind"]}" id="{row_id}">'
            f'<span class="line-no old" aria-label="{html.escape(labels["old_line"], quote=True)}">{old}</span>'
            f'<span class="line-no new" aria-label="{html.escape(labels["new_line"], quote=True)}">{new}</span>'
            f'<span class="sign" aria-hidden="true">{"-" if row["kind"] == "delete" else "+" if row["kind"] == "add" else " "}</span>'
            f"<code>{html.escape(row['content']) or ' '}</code>"
            f'<a class="row-permalink" href="#{row_target}" aria-label="{html.escape(labels["open_file"], quote=True)}">¶</a></div>{note}'
        )
    return f'<div class="diff-block">{"".join(rows_html)}</div>'


def render_manifest(data: dict[str, Any]) -> str:
    title, lang = html.escape(data["title"]), html.escape(data["language"], quote=True)
    summary = html.escape(data.get("summary", ""))
    labels = data["labels"]
    nav: list[str] = []
    sections: list[str] = []
    for fi, change in enumerate(data["changes"], 1):
        file_id = f"file-{fi}"
        path = html.escape(change["file"])
        nav.append(f'<a href="#{file_id}">{path}</a>')
        blocks = "".join(
            render_block(fi, bi, block, labels)
            for bi, block in enumerate(change["blocks"], 1)
        )
        sections.append(
            f'<details class="file" id="{file_id}" open><summary>{path}</summary>{blocks}</details>'
        )
    return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>
:root{{--bg:#f6f8fa;--border:#d0d7de;--ink:#1f2328;--muted:#59636e;--code:#fff;--add:#eaf7ee;--addline:#1a7f37;--del:#ffebe9;--delline:#cf222e;--comment:#fff8c5;--blue:#0969da}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}}
header{{background:#fff;border-bottom:1px solid var(--border);padding:22px max(16px,calc((100vw - 1180px)/2)) 16px}}h1{{margin:0;font-size:1.45rem;line-height:1.25}}.summary{{margin:7px 0 0;color:var(--muted)}}nav{{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}}nav a{{border:1px solid var(--border);border-radius:6px;padding:3px 9px;color:var(--blue);text-decoration:none;font-size:.85rem}}
main{{max-width:1180px;margin:22px auto;padding:0 14px 48px}}details.file{{margin-bottom:18px;background:#fff;border:1px solid var(--border);border-radius:7px;overflow:hidden}}details.file>summary{{padding:11px 14px;background:#f6f8fa;border-bottom:1px solid var(--border);font:600 13px ui-monospace,SFMono-Regular,Consolas,monospace;cursor:pointer;overflow-wrap:anywhere}}.diff-block+.diff-block{{border-top:1px solid var(--border)}}
.diff-row,.comment-row{{display:grid;grid-template-columns:4.2rem 4.2rem 1.2rem minmax(0,1fr) 1.4rem;font:12px/1.55 ui-monospace,SFMono-Regular,Consolas,monospace;min-height:1.8rem}}.diff-row{{background:var(--code);scroll-margin-top:10px}}.diff-row.context{{color:#1f2328}}.diff-row.add{{background:var(--add)}}.diff-row.delete{{background:var(--del)}}.line-no{{color:#6e7781;text-align:right;padding:2px 8px;user-select:none;border-right:1px solid #eaeef2}}.sign{{text-align:center;color:#6e7781;user-select:none}}.add .sign{{color:var(--addline);font-weight:700}}.delete .sign{{color:var(--delline);font-weight:700}}code{{white-space:pre-wrap;overflow-wrap:anywhere;padding:2px 6px}}.row-permalink,.permalink{{color:#6e7781;text-decoration:none;opacity:0}}.diff-row:hover .row-permalink,.row-permalink:focus,.permalink,.comment-thread:hover .permalink{{opacity:1}}.comment-row{{scroll-margin-top:10px}}.comment-row.add{{background:var(--add)}}.comment-row.delete{{background:var(--del)}}.comment-gutter{{grid-column:1/4;border-right:1px solid #eaeef2}}.comment-thread{{grid-column:4/6;margin:5px 8px 7px 0;border:1px solid #d0d7de;border-radius:7px;background:#fff;box-shadow:0 1px 2px #1f23280f;font:13px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;overflow:hidden}}.comment-thread>summary{{padding:9px 12px;color:#59636e;border-bottom:1px solid #d8dee4;cursor:pointer;list-style-position:inside}}.comment-body{{position:relative;padding:10px 14px 12px}}.comment-author{{font-weight:600;color:#1f2328}}.comment-body p{{margin:8px 26px 0 0;white-space:pre-wrap;overflow-wrap:anywhere}}.comment-body .permalink{{position:absolute;right:12px;top:10px}}
.hunk-row{{display:grid;grid-template-columns:4.2rem 4.2rem 1.2rem minmax(0,1fr) 1.4rem;background:#ddf4ff;color:#0550ae;font:12px/1.55 ui-monospace,SFMono-Regular,Consolas,monospace;min-height:1.8rem}}
:focus-visible{{outline:2px solid #54aeff;outline-offset:2px}}#file-1:target{{scroll-margin-top:10px}}@media(max-width:560px){{.diff-row,.comment-row{{grid-template-columns:2.8rem 2.8rem 1rem minmax(0,1fr) 1rem;font-size:11px}}header{{padding:16px}}main{{padding:0 8px 32px}}.comment-card{{font-size:12px}}}}
</style></head><body><header><h1>{title}</h1>{f'<p class="summary">{summary}</p>' if summary else ""}<nav aria-label="{html.escape(labels["navigation"], quote=True)}">{"".join(nav)}</nav></header><main>{"".join(sections)}</main></body></html>'''


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", "-o", type=Path, required=True)
    args = parser.parse_args()
    try:
        data = validate_manifest(json.loads(args.manifest.read_text(encoding="utf-8")))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(render_manifest(data), encoding="utf-8")
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
