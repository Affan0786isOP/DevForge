#!/usr/bin/env python3
"""Restore and verify DemoForge's pinned CC0 SFX assets without creating a skill."""
from __future__ import annotations
import argparse, hashlib, json, os, tempfile, urllib.error, urllib.request
from pathlib import Path

SOURCE_REPO="latent-spaces/brag"
SOURCE_COMMIT="06379432a9243c951dfcc051153be18d2d261044"
SOURCE_PATH="skills/brag/assets/sfx"

def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()

def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination",type=Path,default=Path(__file__).resolve().parents[1]/"assets"/"sfx")
    parser.add_argument("--dry-run",action="store_true",help="Report missing or invalid assets without downloading")
    parser.add_argument("--verify-only",action="store_true",help="Verify all files and never download")
    parser.add_argument("--overwrite",action="store_true",help="Replace existing files whose content does not match the pinned source")
    parser.add_argument("--timeout",type=int,default=45)
    args=parser.parse_args()
    manifest_path=Path(__file__).resolve().parents[1]/"assets"/"sfx"/"source-manifest.json"
    manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
    root=args.destination.resolve()
    missing=[];invalid=[];restored=[];verified=[];failed=[]
    for item in manifest["assets"]:
        rel=Path(item["path"])
        if rel.is_absolute() or ".." in rel.parts:
            failed.append(f"Unsafe manifest path: {rel}");continue
        target=root/rel
        if target.is_file():
            digest=git_blob_sha(target.read_bytes())
            if digest==item["git_blob_sha"]:
                verified.append(str(rel));continue
            invalid.append(str(rel))
            if not args.overwrite or args.verify_only or args.dry_run:
                continue
        else:
            missing.append(str(rel))
            if args.verify_only or args.dry_run:
                continue
        url=f"https://raw.githubusercontent.com/{SOURCE_REPO}/{SOURCE_COMMIT}/{SOURCE_PATH}/{rel.as_posix()}"
        try:
            request=urllib.request.Request(url,headers={"User-Agent":"DevForge-DemoForge-SFX-sync/1.0"})
            with urllib.request.urlopen(request,timeout=args.timeout) as response:
                data=response.read()
            if git_blob_sha(data)!=item["git_blob_sha"]:
                failed.append(f"Source hash mismatch: {rel}");continue
            target.parent.mkdir(parents=True,exist_ok=True)
            fd,tmp_name=tempfile.mkstemp(prefix=".demoforge-sfx-",dir=target.parent)
            try:
                with os.fdopen(fd,"wb") as out:out.write(data)
                os.replace(tmp_name,target)
            finally:
                if os.path.exists(tmp_name):os.unlink(tmp_name)
            restored.append(str(rel))
        except (OSError,urllib.error.URLError,TimeoutError) as exc:
            failed.append(f"{rel}: {exc}")
    result={"ok":not failed and not invalid and (not (args.verify_only or args.dry_run) or not missing),
            "source_commit":SOURCE_COMMIT,"expected_assets":len(manifest["assets"]),
            "verified_existing":len(verified),"missing":len(missing),"invalid_existing":len(invalid),
            "restored":len(restored),"failed":failed}
    if args.dry_run or args.verify_only:result["missing_paths"]=missing;result["invalid_paths"]=invalid
    print(json.dumps(result,indent=2))
    return 0 if result["ok"] else 1

if __name__=="__main__":raise SystemExit(main())
