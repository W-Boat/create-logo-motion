#!/usr/bin/env python3
"""Check vector structure and encoded video specifications, not visual quality."""
import argparse
import json
import math
import shutil
import subprocess
import xml.etree.ElementTree as ET
from collections import Counter
from fractions import Fraction
from pathlib import Path


def svg_report(path):
    result = {"file": str(path), "scope": "structure-only", "errors": [], "warnings": []}
    root = ET.parse(path).getroot()
    nodes = list(root.iter())
    tag = lambda node: node.tag.rsplit("}", 1)[-1]
    if tag(root) != "svg":
        result["errors"].append("Root element must be svg")
    try:
        viewbox = [float(x) for x in root.attrib["viewBox"].replace(",", " ").split()]
        assert len(viewbox) == 4 and all(math.isfinite(v) for v in viewbox)
        assert viewbox[2] > 0 and viewbox[3] > 0
        result["viewBox"] = viewbox
    except (KeyError, ValueError, AssertionError):
        result["errors"].append("A finite positive viewBox is required")
    counts = Counter(tag(node) for node in nodes)
    result["path_count"] = counts["path"]
    result["shape_count"] = sum(counts[k] for k in ("path", "rect", "circle", "ellipse", "polygon", "polyline", "line"))
    if result["shape_count"] == 0:
        result["errors"].append("No vector geometry found")
    if counts["image"] or counts["feImage"]:
        result["errors"].append("Embedded/linked raster imagery is not an outlined vector logo")
    if counts["foreignObject"]:
        result["errors"].append("foreignObject is not a portable vector logo component")
    ids = [node.attrib["id"] for node in nodes if node.attrib.get("id")]
    duplicate_ids = sorted(key for key, count in Counter(ids).items() if count > 1)
    if duplicate_ids:
        result["errors"].append("Duplicate component IDs: " + ", ".join(duplicate_ids))
    if counts["text"]:
        result["warnings"].append("Live text depends on font availability; supply font provenance or outline a release copy")
    if counts["path"] and any(tag(n) == "path" and not n.attrib.get("id") for n in nodes):
        result["warnings"].append("Some paths lack stable IDs for later maintenance")
    external = [value for node in nodes for key, value in node.attrib.items()
                if key.rsplit("}", 1)[-1] == "href" and value and not value.startswith("#")]
    if external:
        result["errors"].append("External references prevent standalone reproduction")
    result["warnings"].append("Inspect spelling, silhouette, optical spacing and small-size legibility visually")
    return result


def video_report(path, args):
    if not shutil.which("ffprobe"):
        raise ValueError("Install FFmpeg/ffprobe to inspect video specifications")
    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=codec_name,width,height,r_frame_rate,avg_frame_rate,nb_frames,duration",
        "-show_entries", "format=duration", "-of", "json", str(path)], text=True)
    data = json.loads(raw)
    stream = data["streams"][0]
    result = {"file": str(path), "scope": "encoded-metadata", "actual": stream,
              "errors": [], "warnings": []}
    for key in ("width", "height"):
        expected = getattr(args, key)
        if expected is not None and stream.get(key) != expected:
            result["errors"].append(f"{key}: expected {expected}, got {stream.get(key)}")
    fps = float(Fraction(stream["avg_frame_rate"]))
    if args.fps is not None:
        for field in ("avg_frame_rate", "r_frame_rate"):
            if abs(float(Fraction(stream[field])) - args.fps) > 1e-6:
                result["errors"].append(f"{field}: expected {args.fps}, got {stream[field]}")
    duration = float(stream.get("duration", data.get("format", {}).get("duration", 0)))
    if args.duration is not None and abs(duration - args.duration) > .5 / max(fps, 1) + 1e-6:
        result["errors"].append(f"duration: expected {args.duration}, got {duration}")
    expected_frames = round((args.duration if args.duration is not None else duration) *
                            (args.fps if args.fps is not None else fps))
    count = stream.get("nb_frames", "N/A")
    if str(count).isdigit():
        if int(count) != expected_frames:
            result["errors"].append(f"frame count: expected {expected_frames}, got {count}")
    else:
        result["warnings"].append("Frame count unavailable; decode/count frames before claiming an exact count")
    result["warnings"].append("Metadata does not prove temporal smoothness; inspect rendered motion and its source")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--svg", type=Path)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--width", type=int)
    parser.add_argument("--height", type=int)
    parser.add_argument("--fps", type=float)
    parser.add_argument("--duration", type=float)
    args = parser.parse_args()
    if not args.svg and not args.video:
        parser.error("Provide --svg and/or --video")
    reports = []
    for kind, path in (("svg", args.svg), ("video", args.video)):
        if path is None:
            continue
        try:
            reports.append(svg_report(path) if kind == "svg" else video_report(path, args))
        except (OSError, ValueError, KeyError, IndexError, ZeroDivisionError,
                ET.ParseError, subprocess.CalledProcessError) as error:
            reports.append({"file": str(path), "errors": [str(error)], "warnings": []})
    passed = all(not report["errors"] for report in reports)
    print(json.dumps({"passed": passed, "reports": reports}, ensure_ascii=False, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
