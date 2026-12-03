#!/usr/bin/env python3
"""Deterministic DemoForge production input and delivery validator."""
from __future__ import annotations
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

DURATION_RE = re.compile(r"^##\s*Duration:\s*([0-9]+(?:\.[0-9]+)?)\s*(?:s|sec(?:onds?)?)\b", re.I)
FORMAT_RE = re.compile(r"^##\s*Format:\s*(landscape|vertical|portrait|square|custom)\s*—\s*(\d+)\s*x\s*(\d+)\s*$", re.I)
SCENE_RE = re.compile(r"^###\s+Scene\s+\d+.*?—\s*([0-9]+(?:\.[0-9]+)?)\s*s\s*$", re.I)
DELIVERABLES = ("demoforge.mp4", "demoforge.jpg", "delivery-report.md", "composition/index.html")

def parse_plan(path: Path, allow_custom_duration: bool = True) -> dict:
    if not path.is_file():
        raise ValueError(f"Production brief not found: {path}")
    lines = path.read_text(encoding="utf-8").splitlines()
    duration_match = next((m for line in lines if (m := DURATION_RE.match(line.strip()))), None)
    format_match = next((m for line in lines if (m := FORMAT_RE.match(line.strip()))), None)
    scenes = [float(m.group(1)) for line in lines if (m := SCENE_RE.match(line.strip()))]
    errors=[]
    target=float(duration_match.group(1)) if duration_match else None
    fmt=format_match.group(1).lower() if format_match else None
    dims=(int(format_match.group(2)),int(format_match.group(3))) if format_match else None
    if duration_match is None: errors.append("Missing target duration (expected ## Duration: 24s).")
    if format_match is None: errors.append("Missing output profile (expected ## Format: landscape — 1920x1080).")
    if scenes and target is not None:
        total=round(sum(scenes),3)
        if abs(total-target)>0.05: errors.append(f"Supplied scene/clip durations total {total:g}s but target is {target:g}s (tolerance 0.05s).")
    if dims:
        w,h=dims
        if min(w,h)<720 or max(w,h)>4096: errors.append(f"Dimensions must be 720–4096 pixels per side; got {w}x{h}.")
        if w%2 or h%2: errors.append(f"H.264-compatible dimensions must be even; got {w}x{h}.")
        if fmt=="landscape" and w<=h: errors.append("Landscape profile requires width greater than height.")
        if fmt in ("vertical","portrait") and h<=w: errors.append("Vertical/portrait profile requires height greater than width.")
        if fmt=="square" and w!=h: errors.append("Square profile requires equal width and height.")
        ratio=w/h
        if fmt=="landscape" and not 1.30<=ratio<=2.40: errors.append(f"Landscape ratio {ratio:.3f} outside supported 1.30–2.40 range.")
        if fmt in ("vertical","portrait") and not 0.40<=ratio<=0.77: errors.append(f"Vertical ratio {ratio:.3f} outside supported 0.40–0.77 range.")
        if fmt=="square" and not 0.98<=ratio<=1.02: errors.append("Square profile must be approximately 1:1.")
    return {"production_brief":str(path),"target_duration_seconds":target,"scene_durations_seconds":scenes,
            "format":fmt,"dimensions":list(dims) if dims else None,"errors":errors}

def probe(path: Path, ffprobe: str) -> dict:
    cmd=[ffprobe,"-v","error","-count_frames","-select_streams","v:0",
         "-show_entries","stream=codec_type,codec_name,width,height,avg_frame_rate,nb_read_frames",
         "-show_entries","format=format_name,duration","-of","json",str(path)]
    proc=subprocess.run(cmd,check=True,capture_output=True,text=True,timeout=90)
    return json.loads(proc.stdout)

def validate_delivery(output_dir: Path, brief: dict, require_rendered: bool=False) -> dict:
    result={"output_dir":str(output_dir),"files":{},"errors":[]}
    if not require_rendered: return result
    for name in DELIVERABLES:
        path=output_dir/name; size=path.stat().st_size if path.is_file() else 0
        result["files"][name]={"exists":path.is_file(),"size_bytes":size}
        if size<=0: result["errors"].append(f"Required deliverable missing or empty: {name}")
    ffprobe=shutil.which("ffprobe")
    if not ffprobe:
        result["errors"].append("ffprobe is required for production delivery but was not found on PATH.")
        return result
    video=output_dir/"demoforge.mp4"; poster=output_dir/"demoforge.jpg"
    if video.is_file() and video.stat().st_size>0:
        try:
            meta=probe(video,ffprobe); streams=meta.get("streams",[]); fmt=meta.get("format",{})
            if not streams: result["errors"].append("MP4 has no decodable video stream.")
            else:
                s=streams[0]
                if s.get("codec_type")!="video": result["errors"].append("Selected MP4 stream is not video.")
                if s.get("codec_name") not in ("h264","avc1"): result["errors"].append(f"Expected H.264 video, got {s.get('codec_name')!r}.")
                expected=brief.get("dimensions"); actual=[s.get("width"),s.get("height")]
                if expected and actual!=expected: result["errors"].append(f"Video dimensions {actual[0]}x{actual[1]} do not match brief {expected[0]}x{expected[1]}.")
                if s.get("nb_read_frames") is not None and int(s["nb_read_frames"])<=0: result["errors"].append("Video contains no decodable frames.")
            names=fmt.get("format_name","")
            if "mp4" not in names and "mov" not in names: result["errors"].append(f"Expected MP4-compatible container, got {names!r}.")
            duration=float(fmt.get("duration",0) or 0); target=brief.get("target_duration_seconds")
            if duration<=0: result["errors"].append("MP4 duration is missing or invalid.")
            elif target is not None and abs(duration-float(target))>0.5: result["errors"].append(f"Rendered duration {duration:.3f}s differs from target {float(target):.3f}s by more than 0.5s.")
            result["video_metadata"]=meta
        except (subprocess.SubprocessError,json.JSONDecodeError,ValueError,KeyError) as exc: result["errors"].append(f"ffprobe could not validate MP4: {exc}")
    if poster.is_file() and poster.stat().st_size>0:
        try:
            meta=probe(poster,ffprobe); streams=meta.get("streams",[])
            if not streams: result["errors"].append("Poster is not a readable image.")
            else:
                s=streams[0]
                if s.get("codec_name") not in ("mjpeg","jpeg"): result["errors"].append(f"Poster is not JPEG/MJPEG: {s.get('codec_name')!r}.")
                expected=brief.get("dimensions"); actual=[s.get("width"),s.get("height")]
                if expected and actual!=expected: result["errors"].append(f"Poster dimensions {actual[0]}x{actual[1]} do not match {expected[0]}x{expected[1]}.")
            result["poster_metadata"]=meta
        except (subprocess.SubprocessError,json.JSONDecodeError,ValueError,KeyError) as exc: result["errors"].append(f"ffprobe could not validate poster: {exc}")
    return result

def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan",type=Path,required=True,help="Existing production brief with Duration and Format lines")
    parser.add_argument("--output-dir",type=Path,default=Path("."))
    parser.add_argument("--require-rendered",action="store_true")
    parser.add_argument("--allow-custom-duration",action="store_true",help="Compatibility flag; user-directed durations are supported")
    args=parser.parse_args()
    try: brief=parse_plan(args.plan,args.allow_custom_duration)
    except (OSError,ValueError) as exc:
        print(json.dumps({"ok":False,"errors":[str(exc)]},indent=2));return 2
    delivery=validate_delivery(args.output_dir,brief,args.require_rendered)
    result={"ok":not (brief["errors"] or delivery["errors"]),"brief":brief,"delivery":delivery}
    print(json.dumps(result,indent=2,sort_keys=True));return 0 if result["ok"] else 1

if __name__=="__main__": sys.exit(main())
