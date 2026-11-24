"""Behavioral tests for the standalone review-page renderer."""

import importlib.util
import pathlib
import unittest

SCRIPT = pathlib.Path(__file__).with_name("render_review_page.py")
spec = importlib.util.spec_from_file_location("render_review_page", SCRIPT)
renderer = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(renderer)


class RenderTests(unittest.TestCase):
    def test_numbers_continue_independently_across_hunks(self):
        rows = renderer.parse_rows(
            [
                "@@ -2,2 +4,2 @@",
                " a",
                "-b",
                "+B",
                "@@ -20,1 +30,1 @@",
                "-x",
                "+y",
            ],
            [],
        )
        self.assertEqual(
            [(r["kind"], r["old"], r["new"]) for r in rows],
            [
                ("hunk", None, None),
                ("context", 2, 4),
                ("delete", 3, None),
                ("add", None, 5),
                ("hunk", None, None),
                ("delete", 20, None),
                ("add", None, 30),
            ],
        )

    def test_additions_and_deletions_keep_source_order(self):
        rows = renderer.parse_rows(
            ["@@ -1,2 +1,2 @@", "-first", "+second", "-third", "+fourth"], []
        )
        self.assertEqual(
            [(r["kind"], r["content"]) for r in rows],
            [
                ("hunk", "@@ -1,2 +1,2 @@"),
                ("delete", "first"),
                ("add", "second"),
                ("delete", "third"),
                ("add", "fourth"),
            ],
        )

    def test_code_starting_with_plus_or_minus_is_not_mistaken_for_metadata(self):
        rows = renderer.parse_rows(["@@ -1,1 +1,1 @@", "---flag", "+++feature"], [])
        self.assertEqual(
            [(r["kind"], r["content"]) for r in rows],
            [("hunk", "@@ -1,1 +1,1 @@"), ("delete", "--flag"), ("add", "++feature")],
        )

    def test_comment_is_after_line_and_has_reciprocal_permalink(self):
        block = {
            "id": "demo",
            "diff_lines": ["@@ -1 +1 @@", "-old", "+new"],
            "line_notes": [{"line": 3, "text": "Why <this> changed"}],
        }
        rendered = renderer.render_block(
            1,
            1,
            block,
            {
                "open_file": "Open",
                "return_to_line": "Back",
                "old_line": "Old",
                "new_line": "New",
                "comment_on_line": "Comment on line",
            },
        )
        line_id = "file-1-block-1-demo-line-3"
        comment_id = line_id + "-comment"
        self.assertLess(
            rendered.index(f'id="{line_id}"'), rendered.index(f'id="{comment_id}"')
        )
        self.assertIn(f'href="#{comment_id}"', rendered)
        self.assertIn(f'href="#{line_id}"', rendered)
        self.assertIn("Comment on line R1", rendered)
        self.assertIn('<details class="comment-thread"', rendered)
        self.assertIn('id="' + comment_id + '" open>', rendered)
        self.assertIn('<div class="comment-author">Codex</div>', rendered)
        self.assertIn("Why &lt;this&gt; changed", rendered)

    def test_removed_line_comment_uses_left_side_and_old_number(self):
        block = {
            "diff_lines": ["@@ -8,1 +8,1 @@", "-gone", "+added"],
            "line_notes": [{"line": 2, "text": "Reason"}],
        }
        rendered = renderer.render_block(
            1,
            1,
            block,
            {
                "open_file": "Open",
                "return_to_line": "Back",
                "old_line": "Old",
                "new_line": "New",
                "comment_on_line": "Comment on line",
            },
        )
        self.assertIn("Comment on line L8", rendered)

    def test_invalid_note_indices_and_unanchored_blocks_are_rejected(self):
        data = self.manifest()
        data["changes"][0]["blocks"][0]["line_notes"][0]["line"] = 99
        with self.assertRaises(ValueError):
            renderer.validate_manifest(data)
        data = self.manifest()
        data["changes"][0]["blocks"][0]["diff_lines"] = ["+outside hunk"]
        data["changes"][0]["blocks"][0]["line_notes"][0]["line"] = 1
        with self.assertRaises(ValueError):
            renderer.validate_manifest(data)
        data = self.manifest()
        data["changes"][0]["blocks"][0]["line_notes"] = []
        with self.assertRaises(ValueError):
            renderer.validate_manifest(data)

    def test_output_is_unified_and_escapes_markup(self):
        data = self.manifest()
        data["title"] = "<review>"
        data["changes"][0]["file"] = "src/<file>.go"
        output = renderer.render_manifest(renderer.validate_manifest(data))
        self.assertIn("&lt;review&gt;", output)
        self.assertIn("&lt;file&gt;", output)
        self.assertIn("grid-template-columns:4.2rem 4.2rem", output)
        self.assertIn('class="sign"', output)
        self.assertNotIn("code-pair", output)
        self.assertNotIn("purpose-card", output)
        self.assertNotIn("pane-title", output)
        self.assertIn("@@ -1 +1 @@", output)

    def test_same_block_id_does_not_create_duplicate_anchors(self):
        data = self.manifest()
        duplicate = dict(data["changes"][0]["blocks"][0])
        duplicate["id"] = "same"
        data["changes"][0]["blocks"][0]["id"] = "same"
        data["changes"][0]["blocks"].append(duplicate)
        output = renderer.render_manifest(renderer.validate_manifest(data))
        self.assertEqual(output.count('id="file-1-block-1-same-line-1"'), 1)
        self.assertEqual(output.count('id="file-1-block-2-same-line-1"'), 1)

    @staticmethod
    def manifest():
        return {
            "title": "Review",
            "language": "en",
            "labels": {
                "open_file": "Open",
                "return_to_line": "Back",
                "empty": "",
                "navigation": "Files",
                "old_line": "Old",
                "new_line": "New",
                "comment_on_line": "Comment on line",
            },
            "changes": [
                {
                    "file": "a.go",
                    "blocks": [
                        {
                            "diff_lines": ["@@ -1 +1 @@", "-old", "+new"],
                            "line_notes": [{"line": 3, "text": "Reason"}],
                        }
                    ],
                }
            ],
        }


if __name__ == "__main__":
    unittest.main()
