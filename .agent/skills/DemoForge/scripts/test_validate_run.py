"""Tests for DemoForge production input, delivery and pinned SFX restoration."""
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from validate_run import parse_plan, validate_delivery
from sync_sfx_assets import (
    SOURCE_COMMIT,
    SOURCE_PATH,
    SOURCE_REPO,
    git_blob_sha,
    restore_assets,
    validate_manifest,
)

BRIEF = """# Production brief
## Format: landscape — 1920x1080
## Duration: 18s
### Scene 1 — supplied shot A — 3s
### Scene 2 — supplied shot B — 7s
### Scene 3 — supplied shot C — 5s
### Scene 4 — supplied shot D — 3s
"""
VIDEO = {"streams": [{"codec_type": "video", "codec_name": "h264", "width": 1920, "height": 1080, "avg_frame_rate": "30/1", "nb_read_frames": "540"}], "format": {"format_name": "mov,mp4,m4a", "duration": "18.000"}}
POSTER = {"streams": [{"codec_type": "video", "codec_name": "mjpeg", "width": 1920, "height": 1080, "nb_read_frames": "1"}], "format": {"format_name": "image2", "duration": "0.040"}}


class InputTests(unittest.TestCase):
    def make_brief(self, root, text=BRIEF):
        path = root / "brief.md"
        path.write_text(text, encoding="utf-8")
        return path

    def test_user_duration_and_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = parse_plan(self.make_brief(Path(tmp)))
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["dimensions"], [1920, 1080])

    def test_long_user_requested_video_not_forced_short(self):
        text = BRIEF.replace("Duration: 18s", "Duration: 72s").replace("shot A — 3s", "shot A — 57s")
        with tempfile.TemporaryDirectory() as tmp:
            result = parse_plan(self.make_brief(Path(tmp), text))
        self.assertEqual(result["errors"], [])

    def test_duration_mismatch_and_odd_dimension_fail(self):
        text = BRIEF.replace("1920x1080", "1921x1080").replace("shot D — 3s", "shot D — 2s")
        with tempfile.TemporaryDirectory() as tmp:
            result = parse_plan(self.make_brief(Path(tmp), text))
        self.assertTrue(any("total" in error for error in result["errors"]))
        self.assertTrue(any("even" in error for error in result["errors"]))

    def test_missing_brief(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "Production brief not found"):
                parse_plan(Path(tmp) / "missing.md")


class DeliveryTests(unittest.TestCase):
    def files(self, root):
        for name in ("demoforge.mp4", "demoforge.jpg"):
            (root / name).write_bytes(b"mocked media")
        (root / "delivery-report.md").write_text("QA evidence", encoding="utf-8")
        (root / "composition").mkdir()
        (root / "composition/index.html").write_text("<html></html>", encoding="utf-8")

    def brief(self, root):
        path = root / "brief.md"
        path.write_text(BRIEF, encoding="utf-8")
        return parse_plan(path)

    def side_effect(self, command, **kwargs):
        return Mock(stdout=json.dumps(POSTER if command[-1].endswith(".jpg") else VIDEO))

    def test_valid_mp4_and_separate_poster_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.files(root)
            brief = self.brief(root)
            with patch("validate_run.shutil.which", return_value="/usr/bin/ffprobe"), patch("validate_run.subprocess.run", side_effect=self.side_effect):
                result = validate_delivery(root, brief, True)
        self.assertEqual(result["errors"], [])

    def test_missing_ffprobe_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.files(root)
            brief = self.brief(root)
            with patch("validate_run.shutil.which", return_value=None):
                result = validate_delivery(root, brief, True)
        self.assertTrue(any("required for production" in error for error in result["errors"]))

    def test_wrong_codec_and_dimensions_fail(self):
        bad = {"streams": [dict(VIDEO["streams"][0], codec_name="mpeg4", width=1280)], "format": VIDEO["format"]}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.files(root)
            brief = self.brief(root)

            def probe(command, **kwargs):
                return Mock(stdout=json.dumps(POSTER if command[-1].endswith(".jpg") else bad))

            with patch("validate_run.shutil.which", return_value="/usr/bin/ffprobe"), patch("validate_run.subprocess.run", side_effect=probe):
                result = validate_delivery(root, brief, True)
        self.assertTrue(any("H.264" in error for error in result["errors"]))
        self.assertTrue(any("dimensions" in error for error in result["errors"]))

    def test_missing_deliverables_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            brief = self.brief(root)
            result = validate_delivery(root, brief, True)
        self.assertEqual(len([error for error in result["errors"] if "Required deliverable" in error]), 4)


class SfxRestoreTests(unittest.TestCase):
    def make_manifest(self, entries):
        return {
            "source_repository": SOURCE_REPO,
            "source_commit": SOURCE_COMMIT,
            "source_path": SOURCE_PATH,
            "asset_count": len(entries),
            "assets": entries,
        }

    def entry(self, path, data):
        return {"path": path, "git_blob_sha": git_blob_sha(data), "size_bytes": len(data)}

    def opener_for(self, data, calls=None):
        def open_url(request, timeout):
            if calls is not None:
                calls.append((request.full_url, timeout))
            return io.BytesIO(data)
        return open_url

    def test_restore_missing_file_and_rehash_written_bytes(self):
        data = b"verified-pinned-audio"
        manifest = self.make_manifest([self.entry("ui/click.ogg", data)])
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "sfx"
            calls = []
            result = restore_assets(manifest, destination, opener=self.opener_for(data, calls), expected_asset_count=None)
            written_sha = git_blob_sha((destination / "ui/click.ogg").read_bytes())
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["restored"], 1)
        self.assertEqual(result["verified_final"], 1)
        self.assertEqual(written_sha, manifest["assets"][0]["git_blob_sha"])
        self.assertEqual(len(calls), 1)
        self.assertIn(SOURCE_COMMIT, calls[0][0])

    def test_reject_wrong_download_hash_without_writing(self):
        expected = b"expected source bytes"
        manifest = self.make_manifest([self.entry("impact/hit.wav", expected)])
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "sfx"
            result = restore_assets(manifest, destination, opener=self.opener_for(b"tampered bytes"), expected_asset_count=None)
            self.assertFalse((destination / "impact/hit.wav").exists())
        self.assertFalse(result["ok"])
        self.assertEqual(result["restored"], 0)
        self.assertTrue(any("Source blob hash mismatch" in error for error in result["failed"]))

    def test_mismatched_existing_file_is_not_overwritten_by_default(self):
        expected = b"correct source"
        manifest = self.make_manifest([self.entry("ui/click.ogg", expected)])
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "sfx"
            target = destination / "ui/click.ogg"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"local user file")
            result = restore_assets(manifest, destination, opener=self.opener_for(expected), expected_asset_count=None)
            unchanged = target.read_bytes()
        self.assertFalse(result["ok"])
        self.assertEqual(unchanged, b"local user file")
        self.assertEqual(result["invalid_final"], ["ui/click.ogg"])

    def test_overwrite_replaces_only_after_source_hash_passes(self):
        expected = b"correct source"
        manifest = self.make_manifest([self.entry("ui/click.ogg", expected)])
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "sfx"
            target = destination / "ui/click.ogg"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"old content")
            result = restore_assets(manifest, destination, overwrite=True, opener=self.opener_for(expected), expected_asset_count=None)
            written = target.read_bytes()
        self.assertTrue(result["ok"], result)
        self.assertEqual(written, expected)
        self.assertEqual(result["verified_final"], 1)

    def test_verify_only_reports_missing_without_network(self):
        manifest = self.make_manifest([self.entry("keyboard/key.wav", b"keyboard")])
        with tempfile.TemporaryDirectory() as tmp:
            result = restore_assets(
                manifest,
                Path(tmp) / "sfx",
                verify_only=True,
                opener=lambda *args, **kwargs: self.fail("verify-only must not access the network"),
                expected_asset_count=None,
            )
        self.assertFalse(result["ok"])
        self.assertEqual(result["missing_final"], ["keyboard/key.wav"])

    def test_manifest_rejects_traversal_and_duplicate_paths(self):
        traversal = self.make_manifest([self.entry("../escape.wav", b"x")])
        duplicate = self.make_manifest([
            self.entry("ui/click.wav", b"x"),
            self.entry("ui/click.wav", b"y"),
        ])
        with self.assertRaisesRegex(ValueError, "Unsafe manifest path"):
            validate_manifest(traversal, expected_asset_count=None)
        with self.assertRaisesRegex(ValueError, "Duplicate manifest path"):
            validate_manifest(duplicate, expected_asset_count=None)

    def test_pinned_manifest_has_260_unique_hashable_entries(self):
        manifest_path = Path(__file__).resolve().parents[1] / "assets" / "sfx" / "source-manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        assets = validate_manifest(manifest)
        self.assertEqual(manifest["asset_count"], 260)
        self.assertEqual(len(assets), 260)
        self.assertEqual(len({item["path"] for item in assets}), 260)
        self.assertTrue(all(len(item["git_blob_sha"]) == 40 for item in assets))

    def test_git_blob_sha_matches_git_object_format(self):
        self.assertEqual(git_blob_sha(b"test"), "30d74d258442c7c65512eafab474568dd706c430")


if __name__ == "__main__":
    unittest.main()
