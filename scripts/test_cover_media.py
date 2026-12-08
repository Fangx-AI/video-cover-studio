#!/usr/bin/env python3
"""Integration regression checks using tiny synthetic media and unittest only.

Run: python scripts/test_cover_media.py
Set FFMPEG and FFPROBE to executable paths when they are not on PATH. No user
media is read. Fixtures and command outputs live only in TemporaryDirectory.
"""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("cover_media.py")


def find_program(variable, default):
    value = os.environ.get(variable, default)
    found = shutil.which(value)
    if found:
        return found
    return str(Path(value).resolve()) if Path(value).is_file() else None


class CoverMediaIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ffmpeg = find_program("FFMPEG", "ffmpeg")
        cls.ffprobe = find_program("FFPROBE", "ffprobe")
        if not cls.ffmpeg or not cls.ffprobe:
            raise unittest.SkipTest(
                "FFmpeg/ffprobe unavailable; install FFmpeg or set FFMPEG and "
                "FFPROBE to their executable paths."
            )
        cls.workspace = tempfile.TemporaryDirectory(prefix="video-cover-regression-")
        cls.addClassCleanup(cls.workspace.cleanup)
        cls.root = Path(cls.workspace.name)
        cls.video = cls.root / "fixture.mp4"
        cls.portrait = cls.root / "portrait.png"
        cls.landscape = cls.root / "landscape.png"
        commands = [
            ["-f", "lavfi", "-i", "testsrc=size=96x64:rate=5:duration=1.2",
             "-c:v", "mpeg4", "-pix_fmt", "yuv420p", str(cls.video)],
            ["-f", "lavfi", "-i", "color=c=navy:s=60x80", "-frames:v", "1",
             "-update", "1", str(cls.portrait)],
            ["-f", "lavfi", "-i", "color=c=navy:s=80x60", "-frames:v", "1",
             "-update", "1", str(cls.landscape)],
        ]
        for arguments in commands:
            result = subprocess.run(
                [cls.ffmpeg, "-hide_banner", "-nostdin", "-loglevel", "error", "-n"]
                + arguments, capture_output=True, text=True, encoding="utf-8",
                errors="replace", timeout=30,
            )
            if result.returncode:
                raise RuntimeError(f"Cannot generate synthetic fixture: {result.stderr}")
        cls.source_hash = hashlib.sha256(cls.video.read_bytes()).digest()

    def setUp(self):
        self.workspace = tempfile.TemporaryDirectory(prefix="case-", dir=self.root)
        self.addCleanup(self.workspace.cleanup)
        self.out = Path(self.workspace.name) / "中文 空格"
        self.out.mkdir()

    def tearDown(self):
        self.assertEqual(hashlib.sha256(self.video.read_bytes()).digest(), self.source_hash)

    def cli(self, arguments, expected=0):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--ffmpeg", self.ffmpeg,
             "--ffprobe", self.ffprobe] + arguments,
            capture_output=True, text=True, encoding="utf-8", errors="strict", timeout=60,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result

    def data(self, arguments, expected=0):
        return json.loads(self.cli(arguments, expected).stdout)

    def test_probe_reads_real_fixture_metadata(self):
        info = self.data(["probe", "--input", str(self.video)])
        self.assertEqual((info["width"], info["height"]), (96, 64))
        self.assertEqual(info["fps"], 5.0)
        self.assertAlmostEqual(info["duration_seconds"], 1.2, delta=0.1)

    def test_frame_preserves_existing_output(self):
        output = self.out / "single frame.png"
        result = self.data(["frame", "--video", str(self.video), "--timestamp", "0.4",
                            "--output", str(output)])
        self.assertEqual(Path(result["output"]), output)
        self.assertAlmostEqual(result["source_pts_seconds"], 0.4, places=3)
        info = self.data(["probe", "--input", str(output)])
        self.assertEqual((info["width"], info["height"]), (96, 64))
        original = output.read_bytes()
        self.cli(["frame", "--video", str(self.video), "--timestamp", "0.6",
                  "--output", str(output)], expected=2)
        self.assertEqual(output.read_bytes(), original)

    def test_sample_produces_frames_manifest_and_contact_sheet(self):
        result = self.data(["sample", "--video", str(self.video), "--output-dir",
                            str(self.out / "samples"), "--count", "3", "--columns", "2",
                            "--thumb-width", "96"])
        manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
        self.assertEqual(result["count"], 3)
        self.assertEqual(len(manifest["frames"]), 3)
        timestamps = []
        for frame in manifest["frames"]:
            self.assertTrue((Path(result["output_dir"]) / frame["file"]).is_file())
            self.assertIsNotNone(frame["source_pts_seconds"])
            timestamps.append(frame["source_pts_seconds"])
        self.assertEqual(timestamps, sorted(timestamps))
        self.assertGreaterEqual(timestamps[0], 0)
        self.assertLess(timestamps[-1], 1.2)
        sheet = self.data(["probe", "--input", result["contact_sheet"]])
        self.assertGreater(sheet["width"], 96)
        self.assertGreater(sheet["height"], 64)

    def test_exact_ratios_and_mismatch_exit_code(self):
        for image, ratio in [(self.portrait, "3:4"), (self.landscape, "4:3")]:
            with self.subTest(ratio=ratio):
                self.assertTrue(self.data(["check", "--image", str(image),
                                           "--ratio", ratio])["matches"])
        mismatch = self.data(["check", "--image", str(self.landscape),
                              "--ratio", "3:4"], expected=1)
        self.assertFalse(mismatch["matches"])

    def test_invalid_timestamp_does_not_create_output(self):
        for timestamp in ["9", "nan"]:
            with self.subTest(timestamp=timestamp):
                output = self.out / f"invalid-{timestamp}.png"
                self.cli(["frame", "--video", str(self.video), "--timestamp", timestamp,
                          "--output", str(output)], expected=2)
                self.assertFalse(output.exists())

    def test_nonempty_sample_directory_is_untouched(self):
        marker = self.out / "keep.txt"
        marker.write_text("keep this file", encoding="utf-8")
        self.cli(["sample", "--video", str(self.video), "--output-dir", str(self.out)],
                 expected=2)
        self.assertEqual(marker.read_text(encoding="utf-8"), "keep this file")
        self.assertEqual(list(self.out.iterdir()), [marker])

    def test_missing_binary_has_error_exit_code(self):
        missing = str(self.out / "not-a-real-program")
        probe = self.cli(["probe", "--input", str(self.video), "--ffprobe", missing],
                         expected=2)
        self.assertIn("ffprobe not found", probe.stderr)
        output = self.out / "missing-program.png"
        frame = self.cli(["frame", "--video", str(self.video), "--timestamp", "0.4",
                          "--output", str(output), "--ffmpeg", missing], expected=2)
        self.assertIn("ffmpeg not found", frame.stderr)
        self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
