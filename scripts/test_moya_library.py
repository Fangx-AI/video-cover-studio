#!/usr/bin/env python3
"""Offline integration regression checks with small synthetic raster fixtures."""

import hashlib
import html
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib


SCRIPT = Path(__file__).with_name("moya_library.py")


def png(width, height, color):
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)
    pixels = (b"\0" + bytes(color) * width) * height
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)) \
        + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b"")


class MoyaLibraryTests(unittest.TestCase):
    def setUp(self):
        self.workspace = tempfile.TemporaryDirectory(prefix="moya-library-test-")
        self.addCleanup(self.workspace.cleanup)
        self.root = Path(self.workspace.name) / "中文 Skill"
        self.data_dir = self.root / "data"
        self.images = self.data_dir / "images"
        self.images.mkdir(parents=True)
        self.rows = []
        entries = [
            ("ai", "github-note", "GitHub 新手项目页面", "AI工具", "GitHub", 5, 1),
            ("general", "github-note", "GitHub 零基础", "科技", "GitHub", 50, 1),
            ("general", "wear", "冬季通勤穿搭", "穿搭", "穿搭", 90000, 2),
            ("ai", "codex", "Codex 编程助手", "AI编程", "Codex", None, 3),
            ("general", "thailand", "Thailand旅行日记", "旅行", "旅行", 999999, 4),
            ("general", "nail", "Minimal nail design", "美甲", "美甲", 800000, 5),
            ("ai", "painting", "AI绘画灵感教程", "AI绘画", "AI绘画", 30, 6),
            ("ai", "source-query-only", "封面设计技巧", "设计", "GitHub", 900000, 7),
            ("ai", "untrusted", '<script>alert(1)</script> GitHub "title" & data', "科技", "GitHub", 10, 8),
            ("ai", "chatgpt", "Chat GPT 常见问题", "AI工具", "ChatGPT", 2, 9),
        ]
        for collection, note, title, category, query, count, image_number in entries:
            asset = self.asset(image_number)
            self.rows.append({
                "id": f"{collection}:{note}", "collection": collection, "note_id": note,
                "title": title, "author": "Example author", "category": category,
                "query": query, "captured_at": "2026-01-01T00:00:00Z", "likes": count,
                "likes_text": str(count) if count is not None else "unknown", "source_url":
                f"https://www.xiaohongshu.com/explore/{note}", "source_method": "fixture",
                "evidence_status": "captured_snapshot", **asset,
            })
        self.rows[8]["author"] = '"><img src=x onerror=alert(1)>'
        self.rows[8]["source_url"] = "javascript:alert(1)"
        self.history = [{**self.rows[0], "id": "ai:history-only", "note_id": "history-only",
                         "title": "GitHub old snapshot", "likes": 9999999,
                         "evidence_status": "historical_snapshot", **self.asset(10)}]
        self.write_rows("catalog.jsonl", self.rows)
        self.write_rows("history.jsonl", self.history)
        unique = {}
        for row in self.rows + self.history:
            unique.setdefault(row["sha256"], {"sha256": row["sha256"], "image": row["image"],
                "bytes": (self.root / row["image"]).stat().st_size,
                "width": row["width"], "height": row["height"], "collections": [],
                "primary_count": 0, "history_count": 0})
            item = unique[row["sha256"]]
            if row["collection"] not in item["collections"]:
                item["collections"].append(row["collection"])
            item["history_count" if row["evidence_status"] == "historical_snapshot" else "primary_count"] += 1
        self.write_rows("inventory.jsonl", list(unique.values()))
        (self.data_dir / "collections.json").write_text('{"fixture":true}', encoding="utf-8")

    def asset(self, number):
        path = self.images / f"fixture-{number}.png"
        if not path.exists():
            path.write_bytes(png(36, 48, (number, 40, 90)))
        return {"image": path.relative_to(self.root).as_posix(), "width": 36, "height": 48,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}

    def write_rows(self, filename, rows):
        (self.data_dir / filename).write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")

    def cli(self, arguments, expected=0, root=None):
        result = subprocess.run([sys.executable, str(SCRIPT), "--skill-dir", str(root or self.root)]
                                + arguments, capture_output=True, text=True, encoding="utf-8",
                                errors="strict", timeout=20)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result

    def data(self, arguments, expected=0):
        return json.loads(self.cli(arguments, expected).stdout)

    def test_relevance_beats_unrelated_likes_and_same_sha_is_deduplicated(self):
        result = self.data(["search", "--query", "GitHub"])
        ids = {row["id"] for row in result["results"]}
        self.assertEqual(result["results"][0]["id"], "general:github-note")
        self.assertNotIn("general:wear", ids)
        self.assertNotIn("general:thailand", ids)
        self.assertNotIn("ai:history-only", ids)
        self.assertEqual(result["matching_records"], 4)
        self.assertEqual(result["unique_matching_images"], 3)
        self.assertEqual(len(result["results"][0]["same_image_case_ids"]), 2)
        self.assertTrue(Path(result["results"][0]["image_abs"]).is_absolute())
        self.assertTrue(result["results"][0]["match_reasons"])
        self.assertIn("no embeddings", result["analysis"]["method"])

    def test_ai_has_ascii_word_boundaries_and_chinese_aliases(self):
        result = self.data(["search", "--query", "AI"])
        ids = {row["id"] for row in result["results"]}
        self.assertIn("ai:painting", ids)
        self.assertNotIn("general:thailand", ids)
        self.assertNotIn("general:nail", ids)
        alias = self.data(["search", "--query", "聊天GPT"])
        self.assertEqual(alias["results"][0]["id"], "ai:chatgpt")
        self.assertEqual(alias["analysis"]["tokens"], ["chatgpt"])

    def test_same_note_different_snapshot_still_gets_one_comparison_slot(self):
        self.rows[1].update(self.asset(11))
        self.write_rows("catalog.jsonl", self.rows)
        result = self.data(["search", "--query", "GitHub"])
        github = [row for row in result["results"] if row["note_id"] == "github-note"]
        self.assertEqual(len(github), 1)
        self.assertEqual(len(github[0]["same_note_case_ids"]), 2)
        self.assertEqual(len(github[0]["same_image_case_ids"]), 1)
        self.assertEqual(result["unique_matching_images"], 4)
        self.assertEqual(result["deduplicated_cases"], 3)

    def test_same_sha_from_different_notes_still_gets_one_comparison_slot(self):
        self.rows[1].update(id="general:github-other", note_id="github-other")
        self.write_rows("catalog.jsonl", self.rows)
        result = self.data(["search", "--query", "GitHub"])
        sha = self.rows[0]["sha256"]
        matching = [row for row in result["results"] if row["sha256"] == sha]
        self.assertEqual(len(matching), 1)
        self.assertEqual(len(matching[0]["same_image_case_ids"]), 2)
        self.assertEqual(len(matching[0]["same_note_case_ids"]), 1)

    def test_natural_chinese_and_keyword_or_keep_matching_evidence(self):
        result = self.data(["search", "--query", "帮我找一些穿搭封面参考"])
        self.assertEqual([row["id"] for row in result["results"]], ["general:wear"])
        either = self.data(["search", "--query", "GitHub OR Codex"])
        self.assertIn("ai:codex", {row["id"] for row in either["results"]})

    def test_low_unknown_likes_and_collection_category_filters(self):
        result = self.data(["search", "--query", "GitHub OR Codex", "--min-likes", "20"])
        self.assertTrue(result["results"])
        self.assertTrue(all(row["likes"] >= 20 for row in result["results"]))
        self.assertNotIn("ai:codex", {row["id"] for row in result["results"]})
        filtered = self.data(["search", "--query", "AI", "--collection", "ai", "--category", "AI绘画"])
        self.assertEqual([row["id"] for row in filtered["results"]], ["ai:painting"])
        empty = self.data(["search", "--query", "GitHub", "--min-likes", "999999999"])
        self.assertEqual(empty["results"], [])
        self.assertTrue(empty["empty_reason"])

    def test_stats_and_show_use_current_records(self):
        stats = self.data(["stats"])
        self.assertEqual(stats["current_records"], 10)
        self.assertEqual(stats["unique_note_ids"], 9)
        self.assertEqual(stats["current_unique_sha256"], 9)
        self.assertEqual(stats["inventory_unique_sha256"], 10)
        self.assertEqual(stats["history_records"], 1)
        case = self.data(["show", "--id", "ai:codex"])
        self.assertTrue(case["image_exists"])
        self.assertIsNone(case["likes"])
        self.cli(["show", "--id", "ai:history-only"], expected=2)

    def test_search_stats_only_the_returned_images(self):
        from argparse import Namespace
        from unittest.mock import patch
        import runpy
        library = runpy.run_path(str(SCRIPT))
        args = Namespace(query="AI", collection="all", category=None, min_likes=None, order="relevance", limit=1)
        original = Path.is_file
        inspected = []

        def record(path):
            if path.suffix.lower() == ".png":
                inspected.append(path)
            return original(path)

        with patch.object(Path, "is_file", record):
            result = library["search"](self.data_dir.parent.resolve(), args)
        self.assertGreater(result["matching_records"], 1)
        self.assertEqual(len(inspected), 1)
        self.assertTrue(result["results"][0]["image_exists"])

    def test_verify_existing_files_dimensions_hashes_and_missing_file(self):
        result = self.data(["verify", "--hashes"])
        self.assertTrue(result["ok"])
        self.assertEqual(result["hashes_checked"], 10)
        self.assertEqual(result["dimensions_checked"], 10)
        (self.root / self.rows[0]["image"]).write_bytes(png(48, 36, (1, 2, 3)))
        changed = self.data(["verify", "--hashes"], expected=1)
        self.assertTrue(any("Dimensions" in issue["error"] for issue in changed["issues"]))
        self.assertTrue(any("SHA-256" in issue["error"] for issue in changed["issues"]))
        (self.root / self.rows[2]["image"]).unlink()
        missing = self.data(["verify"], expected=1)
        self.assertTrue(any("missing" in issue["error"] for issue in missing["issues"]))

    def test_gallery_escapes_untrusted_text_and_has_no_script_execution(self):
        output = self.root / "gallery.html"
        result = self.data(["gallery", "--query", "GitHub <script>bad()</script>", "--output", str(output)])
        self.assertGreater(result["returned_count"], 0)
        document = output.read_text(encoding="utf-8")
        self.assertIn(html.escape(self.rows[8]["title"], quote=True), document)
        self.assertNotIn("<script>", document)
        self.assertNotIn('<img src=x onerror=', document)
        self.assertNotIn('href="javascript:', document)
        self.assertIn("file:///", document)
        self.cli(["gallery", "--query", "GitHub", "--output", str(output)], expected=2)

    def test_empty_query_missing_data_and_no_match_are_clear(self):
        self.assertIn("empty", self.cli(["search", "--query", "  "], expected=2).stderr)
        self.assertIn("topic keywords", self.cli(["search", "--query", "封面参考"], expected=2).stderr)
        missing = self.cli(["stats"], expected=2, root=self.root / "empty")
        self.assertIn("Missing", missing.stderr)
        empty = self.data(["search", "--query", "quantumteleportation"])
        self.assertEqual(empty["results"], [])
        self.assertTrue(empty["empty_reason"])

    def test_image_paths_cannot_escape_skill_directory(self):
        self.rows[0]["image"] = "../outside.png"
        self.write_rows("catalog.jsonl", self.rows)
        result = self.data(["search", "--query", "GitHub"])
        self.assertTrue(any("escapes" in item["error"] for item in result["ignored_image_references"]))
        self.cli(["show", "--id", "ai:github-note"], expected=2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
