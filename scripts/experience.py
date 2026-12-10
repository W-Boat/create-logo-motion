#!/usr/bin/env python3
"""Store private, scoped Logo design experience; no network or auto-promotion."""
import argparse
import json
import os
import re
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KINDS = {"failure", "critique", "retrospective"}
SCOPES = {"project", "style", "general"}
STATUSES = {"hypothesis", "tested", "user-confirmed", "rejected"}
STYLES = {"none", "minimal-tech"}
TEXT = ("title", "observation", "hypothesis", "action", "result")
REQUIRED = {"project", "style", "kind", "scope", "status", *TEXT,
            "evidence", "tags", "reuse_approved"}
ID = re.compile(r"[0-9a-f]{32}\Z")


def validate(record):
    if not isinstance(record, dict):
        raise ValueError("record must be an object")
    if REQUIRED - record.keys() or record.keys() - REQUIRED - {"supersedes"}:
        raise ValueError("missing or unknown record fields")
    if not isinstance(record["project"], str) or not record["project"].strip() or len(record["project"]) > 120:
        raise ValueError("project must be a nonempty stable ID, max 120 chars")
    for key, options in (("style", STYLES), ("kind", KINDS), ("scope", SCOPES), ("status", STATUSES)):
        if record[key] not in options:
            raise ValueError(f"invalid {key}")
    for key in TEXT:
        value = record[key]
        if not isinstance(value, str) or len(value) > 4000 or (key != "hypothesis" and not value.strip()):
            raise ValueError(f"invalid {key}")
    for key in ("evidence", "tags"):
        value = record[key]
        if not isinstance(value, list) or len(value) > 30 or any(not isinstance(v, str) or not v.strip() or len(v) > 500 for v in value):
            raise ValueError(f"invalid {key}")
    if type(record["reuse_approved"]) is not bool:
        raise ValueError("reuse_approved must be boolean")
    if record["scope"] == "style" and record["style"] == "none":
        raise ValueError("style scope requires an attached style")
    if record["scope"] != "project" and (not record["reuse_approved"] or record["status"] not in {"tested", "user-confirmed"}):
        raise ValueError("reusable scope requires explicit approval and evidence")
    if record["scope"] == "project" and record["reuse_approved"]:
        raise ValueError("project-scope records cannot be reusable")
    if "supersedes" in record and (not isinstance(record["supersedes"], str) or not ID.fullmatch(record["supersedes"])):
        raise ValueError("invalid supersedes ID")


def record_path(root, record_id):
    if not ID.fullmatch(record_id):
        raise ValueError("invalid ID")
    return root / "records" / (record_id + ".json")


def read_record(root, record_id):
    path = record_path(root, record_id)
    if path.is_symlink():
        raise ValueError("symbolic links are not supported")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def add(root, input_path):
    record = json.loads(input_path.read_text(encoding="utf-8-sig"))
    validate(record)
    if "supersedes" in record:
        old = read_record(root, record["supersedes"])
        if old["project"] != record["project"]:
            raise ValueError("supersedes must refer to the same project")
    record["id"] = uuid.uuid4().hex
    record["created_at"] = datetime.now(timezone.utc).isoformat()
    path = record_path(root, record["id"])
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if path.parent.is_symlink():
        raise ValueError("records directory must not be a symlink")
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        json.dump(record, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)
    return record


def query(root, args):
    all_records = [read_record(root, path.stem) for path in (root / "records").glob("*.json") if ID.fullmatch(path.stem)]
    superseded = {r.get("supersedes") for r in all_records}
    def eligible(r):
        if not args.include_superseded and r["id"] in superseded:
            return False
        if r["project"] == args.project:
            return r["scope"] != "style" or r["style"] == args.style
        return (args.include_reusable and r.get("reuse_approved") is True
                and r["status"] in {"tested", "user-confirmed"}
                and (r["scope"] == "general" or (r["scope"] == "style" and r["style"] == args.style and args.style != "none")))
    selected = [r for r in all_records if eligible(r) and (not args.tag or set(args.tag).intersection(r["tags"]))]
    return sorted(selected, key=lambda r: (r["created_at"], r["id"]), reverse=True)[:args.limit]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path(os.environ.get("LOGO_MOTION_DATA_DIR", ROOT / "data")))
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("add"); p.add_argument("--input", type=Path, required=True)
    p = sub.add_parser("list"); p.add_argument("--project", required=True); p.add_argument("--style", choices=sorted(STYLES), default="none")
    p.add_argument("--include-reusable", action="store_true"); p.add_argument("--include-superseded", action="store_true")
    p.add_argument("--tag", action="append"); p.add_argument("--limit", type=int, default=12)
    for cmd in ("show", "delete"):
        p = sub.add_parser(cmd); p.add_argument("--id", required=True)
    args = parser.parse_args()
    root = args.data_dir.expanduser().resolve()
    try:
        if args.command == "add":
            result = add(root, args.input)
        elif args.command == "list":
            if not 1 <= args.limit <= 200:
                raise ValueError("limit must be 1..200")
            result = query(root, args)
        elif args.command == "show":
            result = read_record(root, args.id)
        else:
            path = record_path(root, args.id)
            path.unlink()
            result = {"deleted": args.id}
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
