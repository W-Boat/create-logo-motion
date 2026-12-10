#!/usr/bin/env python3
"""Create logo projects and attach/detach descriptive style defaults safely."""
import argparse
import json
import os
import shutil
import tempfile
import uuid
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
STYLES = ("none", "minimal-tech")


def write_json(path, data):
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                                     suffix=".tmp", delete=False) as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        temporary = Path(handle.name)
    os.replace(temporary, path)


def style_snapshot(style_id):
    if style_id == "none":
        return None, {}
    path = SKILL / "styles" / style_id / "style.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    if data["id"] != style_id or not isinstance(data["defaults"], dict):
        raise ValueError("Invalid style definition")
    return {"id": style_id, "version": data["version"]}, data["defaults"]


def initialize(args):
    output = args.output.expanduser().resolve()
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError("Output must be absent or an empty directory")
    if args.preset == "boatylab" and args.brand not in (None, "boatylab"):
        raise ValueError("The Boatylab preset copies that exact brand. For a new brand, use --style minimal-tech instead.")
    brand = args.brand or ("boatylab" if args.preset else None)
    if not brand or not brand.strip():
        raise ValueError("Specify --brand for a new project")
    style_id = args.style or ("minimal-tech" if args.preset else "none")
    style, defaults = style_snapshot(style_id)
    output.mkdir(parents=True, exist_ok=True)
    export = {
        "preview": {"width": 1920, "height": 1080, "fps": 60},
        "master": {"width": 3840, "height": 2160, "fps": 120},
        "gif": {"optional": True, "width": 1280, "fps": 30},
    }
    manifest = {
        "schema_version": 1,
        "project_type": "logo-motion",
        "project_id": uuid.uuid4().hex,
        "brand": brand,
        "preset": args.preset,
        "state": "brief",
        "style": style,
        "style_defaults": defaults,
        "overrides": {},
        "brief": {"exact_text": brand, "motif": None, "typography": None,
                  "invariants": [], "intended_use": None},
        "motion": {"tail": "off"},
        "export": export,
        "sources": {"svg": None, "renderer": None, "render_config": None},
        "baseline": None,
        "change_log": [],
    }
    if args.preset:
        source = SKILL / "assets" / "examples" / args.preset
        shutil.copytree(source, output, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "output"))
        (output / "maintenance.md").rename(output / "README.md")
        meta = json.loads((output / "preset.json").read_text(encoding="utf-8"))
        manifest["state"] = "latest-delivered"
        manifest["sources"] = {"svg": meta["source_svg"],
                               "renderer": meta["render_entry"],
                               "render_config": meta["render_config"]}
        manifest["motion"] = {"tail": "draw-flow", "parameters_in": meta["render_config"]}
        manifest["baseline"] = {"status": meta["status"], "checksums": meta["checksums"]}
    else:
        for directory in ("assets/references", "assets/vector", "output"):
            (output / directory).mkdir(parents=True, exist_ok=True)
        guide = (SKILL / "assets/templates/project-maintenance.md").read_text(encoding="utf-8")
        (output / "README.md").write_text(guide.replace("{{BRAND}}", brand), encoding="utf-8")
    write_json(output / "project.json", manifest)
    return {"project": str(output), "style": style_id, "preset": args.preset,
            "state": manifest["state"], "source_ready": bool(args.preset)}


def attach_style(args):
    output = args.project.expanduser().resolve()
    path = output / "project.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("project_type") != "logo-motion" or data.get("schema_version") != 1:
        raise ValueError("This is not a supported logo-motion project manifest")
    style, defaults = style_snapshot(args.style)
    old_style = data.get("style")
    changed = old_style != style or data.get("style_defaults") != defaults
    if changed:
        data["style"] = style
        data["style_defaults"] = defaults
        data.setdefault("change_log", []).append({"kind": "style-preferences",
                                                 "from": old_style, "to": style})
        write_json(path, data)
    return {"project": str(output), "style": args.style,
            "changed_files": ["project.json"] if changed else [],
            "note": "Style preferences updated; existing SVG and render configuration are unchanged."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("init", help="Create a new project or copy the Boatylab baseline")
    create.add_argument("--output", type=Path, required=True)
    create.add_argument("--brand")
    create.add_argument("--style", choices=STYLES)
    create.add_argument("--preset", choices=("boatylab",))
    change = commands.add_parser("style", help="Attach/detach preferences without rewriting brand assets")
    change.add_argument("--project", type=Path, required=True)
    change.add_argument("--style", choices=STYLES, required=True)
    args = parser.parse_args()
    try:
        result = initialize(args) if args.command == "init" else attach_style(args)
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
