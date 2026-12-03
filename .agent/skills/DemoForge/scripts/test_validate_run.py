"""Unit tests for DemoForge production input and delivery validation."""
import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch, Mock
from validate_run import parse_plan, validate_delivery
from sync_sfx_assets import git_blob_sha

BRIEF="""# Production brief
## Format: landscape — 1920x1080
## Duration: 18s
### Scene 1 — supplied shot A — 3s
### Scene 2 — supplied shot B — 7s
### Scene 3 — supplied shot C — 5s
### Scene 4 — supplied shot D — 3s
"""
VIDEO={"streams":[{"codec_type":"video","codec_name":"h264","width":1920,"height":1080,"avg_frame_rate":"30/1","nb_read_frames":"540"}],"format":{"format_name":"mov,mp4,m4a","duration":"18.000"}}
POSTER={"streams":[{"codec_type":"video","codec_name":"mjpeg","width":1920,"height":1080,"nb_read_frames":"1"}],"format":{"format_name":"image2","duration":"0.040"}}

class InputTests(unittest.TestCase):
    def make_brief(self,root,text=BRIEF):
        p=root/"brief.md";p.write_text(text,encoding="utf-8");return p
    def test_user_duration_and_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            r=parse_plan(self.make_brief(Path(tmp)))
        self.assertEqual(r["errors"],[]);self.assertEqual(r["dimensions"],[1920,1080])
    def test_long_user_requested_video_not_forced_short(self):
        text=BRIEF.replace("Duration: 18s","Duration: 72s").replace("shot A — 3s","shot A — 57s")
        with tempfile.TemporaryDirectory() as tmp:r=parse_plan(self.make_brief(Path(tmp),text))
        self.assertEqual(r["errors"],[])
    def test_duration_mismatch_and_odd_dimension_fail(self):
        text=BRIEF.replace("1920x1080","1921x1080").replace("shot D — 3s","shot D — 2s")
        with tempfile.TemporaryDirectory() as tmp:r=parse_plan(self.make_brief(Path(tmp),text))
        self.assertTrue(any("total" in e for e in r["errors"]));self.assertTrue(any("even" in e for e in r["errors"]))
    def test_missing_brief(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError,"Production brief not found"):parse_plan(Path(tmp)/"missing.md")

class DeliveryTests(unittest.TestCase):
    def files(self,root):
        for n in ("demoforge.mp4","demoforge.jpg"):(root/n).write_bytes(b"mocked media")
        (root/"delivery-report.md").write_text("QA evidence",encoding="utf-8")
        (root/"composition").mkdir()
        (root/"composition/index.html").write_text("<html></html>",encoding="utf-8")
    def brief(self,root):
        p=root/"brief.md";p.write_text(BRIEF,encoding="utf-8");return parse_plan(p)
    def side_effect(self,command,**kwargs):return Mock(stdout=json.dumps(POSTER if command[-1].endswith(".jpg") else VIDEO))
    def test_valid_mp4_and_separate_poster_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);self.files(root);b=self.brief(root)
            with patch("validate_run.shutil.which",return_value="/usr/bin/ffprobe"),patch("validate_run.subprocess.run",side_effect=self.side_effect):
                r=validate_delivery(root,b,True)
        self.assertEqual(r["errors"],[])
    def test_missing_ffprobe_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);self.files(root);b=self.brief(root)
            with patch("validate_run.shutil.which",return_value=None):r=validate_delivery(root,b,True)
        self.assertTrue(any("required for production" in e for e in r["errors"]))
    def test_wrong_codec_and_dimensions_fail(self):
        bad={"streams":[dict(VIDEO["streams"][0],codec_name="mpeg4",width=1280)],"format":VIDEO["format"]}
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);self.files(root);b=self.brief(root)
            def probe(command,**kwargs):return Mock(stdout=json.dumps(POSTER if command[-1].endswith(".jpg") else bad))
            with patch("validate_run.shutil.which",return_value="/usr/bin/ffprobe"),patch("validate_run.subprocess.run",side_effect=probe):r=validate_delivery(root,b,True)
        self.assertTrue(any("H.264" in e for e in r["errors"]));self.assertTrue(any("dimensions" in e for e in r["errors"]))
    def test_missing_deliverables_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);b=self.brief(root);r=validate_delivery(root,b,True)
        self.assertEqual(len([e for e in r["errors"] if "Required deliverable" in e]),4)

class AssetManifestTests(unittest.TestCase):
    def test_pinned_sfx_manifest_is_complete_and_hashable(self):
        manifest_path=Path(__file__).resolve().parents[1]/'assets'/'sfx'/'source-manifest.json'
        manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
        assets=manifest['assets']
        self.assertEqual(manifest['asset_count'],260)
        self.assertEqual(len(assets),260)
        self.assertEqual(len({item['path'] for item in assets}),260)
        self.assertTrue(all(len(item['git_blob_sha'])==40 for item in assets))

    def test_git_blob_sha_matches_git_object_format(self):
        self.assertEqual(git_blob_sha(b'test'),'30d74d258442c7c65512eafab474568dd706c430')

if __name__=="__main__":unittest.main()
