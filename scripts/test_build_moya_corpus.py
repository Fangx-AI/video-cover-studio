#!/usr/bin/env python3
"""Safety regressions for the stdlib Moya corpus builder; no real corpus writes."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import runpy
import struct
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock
import zlib


BUILDER = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name("build_moya_corpus.py"))))
PUBLIC_NOTE = "69ec41910000000022028531"


def png(width=3, height=2):
    def chunk(kind, payload):
        return (struct.pack(">I", len(payload)) + kind + payload
                + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF))
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress((b"\x00" + b"\x55\x88\xaa" * width) * height))
            + chunk(b"IEND", b""))


class CorpusSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="cover-corpus-safety-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.source = self.root / "source"
        self.output = self.root / "skill"
        (self.source / "images").mkdir(parents=True)
        self.output.mkdir()
        self.original = self.source / "images" / "fixture.png"
        self.original.write_bytes(png())
        self.sha = hashlib.sha256(self.original.read_bytes()).hexdigest()

    def link_directory(self, link, target):
        link.parent.mkdir(parents=True, exist_ok=True)
        try:
            link.symlink_to(target, target_is_directory=True)
        except (OSError, NotImplementedError) as error:
            if os.name != "nt":
                self.skipTest(f"Directory symlinks unavailable in this environment: {error}")
            # NTFS junctions exercise Path.resolve without requiring symlink privilege.
            result = subprocess.run(["cmd.exe", "/c", "mklink", "/J", str(link), str(target)],
                                    capture_output=True, check=False)
            if result.returncode:
                self.skipTest("Neither directory symlinks nor NTFS junctions are available")
        self.addCleanup(self.remove_test_link, link)

    def remove_test_link(self, link):
        # Remove only the test link itself; never recurse through its target.
        self.assertTrue(link.is_relative_to(self.root))
        if link.is_symlink():
            link.unlink()
        elif link.exists():
            link.rmdir()

    def source_state(self):
        return {str(p.relative_to(self.source)): p.read_bytes()
                for p in self.source.rglob("*") if p.is_file()}

    def test_assets_directory_symlink_escape_is_rejected_without_source_writes(self):
        before = self.source_state()
        self.link_directory(self.output / "assets" / "reference-covers", self.source / "images")
        with self.assertRaisesRegex(ValueError, "Output target leaves"):
            BUILDER.collect_inventory({"general": self.source}, self.output)
        self.assertEqual(before, self.source_state())

    def test_image_bucket_symlink_escape_is_rejected_without_source_writes(self):
        before = self.source_state()
        self.link_directory(self.output / "assets" / "reference-covers" / self.sha[:2],
                            self.source / "images")
        with self.assertRaisesRegex(ValueError, "Output target leaves"):
            BUILDER.collect_inventory({"general": self.source}, self.output)
        self.assertEqual(before, self.source_state())

    def test_data_directory_symlink_escape_is_rejected_before_temp_creation(self):
        before = self.source_state()
        self.link_directory(self.output / "data", self.source / "images")
        with self.assertRaisesRegex(ValueError, "Output target leaves"):
            BUILDER.atomic_metadata(self.output, {"catalog.jsonl": "{}\n"})
        self.assertEqual(before, self.source_state())

    def test_final_metadata_symlink_escape_is_rejected_without_replacing_source(self):
        data = self.output / "data"
        data.mkdir()
        link = data / "catalog.jsonl"
        self.link_directory(link, self.source / "images")
        before = self.source_state()
        with self.assertRaisesRegex(ValueError, "Output target leaves"):
            BUILDER.atomic_metadata(self.output, {"catalog.jsonl": "{}\n"})
        self.assertEqual(before, self.source_state())
        self.assertEqual([link], list(data.iterdir()))

    def test_temporary_metadata_path_is_checked_before_creation(self):
        data = self.output / "data"
        data.mkdir()
        # A predictable name models a pre-existing escaped temporary-file target.
        link = data / ".catalog.jsonl.fixed.tmp"
        self.link_directory(link, self.source / "images")
        before = self.source_state()
        globals_ = BUILDER.atomic_metadata.__globals__
        with mock.patch.object(globals_["uuid"], "uuid4", return_value=SimpleNamespace(hex="fixed")):
            with self.assertRaisesRegex(ValueError, "Output target leaves"):
                BUILDER.atomic_metadata(self.output, {"catalog.jsonl": "{}\n"})
        self.assertEqual(before, self.source_state())
        self.assertEqual([link], list(data.iterdir()))

    def test_normal_copy_and_metadata_are_repeatable_without_overwriting_images(self):
        inventory, _, copied, existing = BUILDER.collect_inventory({"general": self.source}, self.output)
        self.assertEqual((1, 0), (copied, existing))
        destination = self.output / inventory[self.sha]["image"]
        before = destination.read_bytes(), destination.stat().st_mtime_ns
        _, _, copied, existing = BUILDER.collect_inventory({"general": self.source}, self.output)
        self.assertEqual((0, 1), (copied, existing))
        self.assertEqual(before, (destination.read_bytes(), destination.stat().st_mtime_ns))
        for _ in range(2):
            BUILDER.atomic_metadata(self.output, {"catalog.jsonl": "{}\n"})
        self.assertEqual("{}\n", (self.output / "data" / "catalog.jsonl").read_text())
        self.assertEqual(["catalog.jsonl"], [p.name for p in (self.output / "data").iterdir()])

    def test_private_paths_and_signed_urls_are_redacted(self):
        private_text = [
            r"D:\private\account\notes.txt", "D:/private/account/notes.txt",
            r"C:\Users\alice\private.txt", r"\\server\private\notes.txt",
            "/home/alice/private/notes.txt", "/Users/alice/private/notes.txt",
            "/root/.ssh/id_rsa", "/var/folders/private/file.txt",
            "https://example.com/image.jpg?token=private-signed-value",
            "https://example.com/image.jpg?signature=private-signed-value",
            "https://example.com/image.jpg?TOKEN=private-signed-value",
            "https://example.com/image.jpg?%74oken=private-signed-value",
            "https://example.com/image.jpg?X-Amz-Signature=private-signed-value",
            "https://example.com/image.jpg?x-goog-credential=private-credential",
            "https://example.com/image.jpg?width=640&access_token=private-signed-value",
            "https://example.com/image.jpg?width=640;signature=private-signed-value",
        ]
        for value in private_text:
            with self.subTest(value=value):
                self.assertEqual("[redacted unsafe source text]", BUILDER.safe_text(value))

    def test_public_text_slashes_and_unsigned_http_links_are_preserved(self):
        public_text = [
            "README/安装说明", "About / README / Releases", "源码 ≠ 安装包",
            "Token成本和HTTP接口", "docs/README.md", "A/B测试",
            "https://example.com/image.jpg?width=640&quality=80",
            "http://www.xiaohongshu.com/explore/" + PUBLIC_NOTE + "?channel=web",
            "https://example.com/docs/home/alice/public-guide",
            "https://example.com/search?q=tokenizer&sort=popular",
        ]
        for value in public_text:
            with self.subTest(value=value):
                self.assertEqual(value, BUILDER.safe_text(value))

    def test_source_query_exports_only_search_phrase(self):
        row = {"evidence": {"pageUrl": "https://www.xiaohongshu.com/search_result?keyword=AI&token=private-signed-value"}}
        self.assertEqual("AI", BUILDER.source_query(row))

    def test_source_url_is_always_canonical_even_for_public_input_query(self):
        inventory, source_map, _, _ = BUILDER.collect_inventory({"general": self.source}, self.output)
        row = {"noteId": PUBLIC_NOTE, "title": "GitHub教程", "author": {"name": "公开作者"},
               "category": "AI", "counts": {"likes": 1000}, "file": "images/fixture.png",
               "sha256": self.sha, "capturedAt": "2026-10-04T15:21:47.673Z",
               "sourceMethod": "browser-snapshot"}
        for raw_url in [
            "http://www.xiaohongshu.com/explore/" + PUBLIC_NOTE + "?channel=public",
            "https://www.xiaohongshu.com/explore/" + PUBLIC_NOTE + "?token=private-signed-value",
            "https://example.com/image.jpg?signature=private-signed-value",
        ]:
            with self.subTest(raw_url=raw_url):
                row["sourceUrl"] = raw_url
                normalized = BUILDER.normalized_record("general", row, self.source, inventory, source_map)
                self.assertEqual("https://www.xiaohongshu.com/explore/" + PUBLIC_NOTE,
                                 normalized["source_url"])
                self.assertNotIn("private-signed-value", json.dumps(normalized))
                self.assertNotIn("?", normalized["source_url"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
