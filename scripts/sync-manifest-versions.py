#!/usr/bin/env python3
"""Keep the plugin and marketplace manifests on the version in VERSION.

The root VERSION file is the single source of truth for the release version.
Run without options to write that version into every manifest below. Run with
--check, as release validation and CI do, to fail when any of them differs.

The per-skill `.claude-plugin/plugin.json` files inside each skill folder carry
their own package versions and are deliberately not covered here.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


KIT_PLUGIN = "fbar-proof-kit"
PLUGIN_MANIFESTS = (
    f"plugins/{KIT_PLUGIN}/.claude-plugin/plugin.json",
    f"plugins/{KIT_PLUGIN}/.codex-plugin/plugin.json",
)
MARKETPLACE_MANIFEST = ".claude-plugin/marketplace.json"


def read_json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} is not a JSON object")
    return data


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def marketplace_entry(data: dict, path: Path) -> dict:
    for entry in data.get("plugins", []):
        if isinstance(entry, dict) and entry.get("name") == KIT_PLUGIN:
            return entry
    raise ValueError(f"{path} has no plugin entry named {KIT_PLUGIN}")


def version_fields(repo_root: Path) -> list[tuple[str, Path, dict, dict]]:
    """Return (label, file, document, object holding "version") for each field."""
    fields: list[tuple[str, Path, dict, dict]] = []
    for relative in PLUGIN_MANIFESTS:
        path = repo_root / relative
        data = read_json(path)
        fields.append((f"{relative}: version", path, data, data))
    path = repo_root / MARKETPLACE_MANIFEST
    data = read_json(path)
    fields.append((f"{MARKETPLACE_MANIFEST}: version", path, data, data))
    fields.append(
        (f"{MARKETPLACE_MANIFEST}: plugins[{KIT_PLUGIN}].version", path, data, marketplace_entry(data, path))
    )
    return fields


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Report differences and change nothing.")
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parents[1]
    version = (repo_root / "VERSION").read_text(encoding="utf-8").strip()
    parts = version.split(".")
    if len(parts) != 3 or not all(part.isdigit() for part in parts):
        print(f"sync-manifest-versions: VERSION must be numeric X.Y.Z, got: {version!r}", file=sys.stderr)
        return 1

    try:
        fields = version_fields(repo_root)
    except (OSError, ValueError) as exc:
        print(f"sync-manifest-versions: {exc}", file=sys.stderr)
        return 1

    stale = [(label, holder.get("version")) for label, _path, _data, holder in fields if holder.get("version") != version]

    if args.check:
        if stale:
            print(f"sync-manifest-versions: these fields do not match VERSION ({version}):", file=sys.stderr)
            for label, found in stale:
                print(f"  {label} is {found!r}", file=sys.stderr)
            print("Fix with: python3 scripts/sync-manifest-versions.py", file=sys.stderr)
            return 1
        print(f"manifest versions match VERSION: {version} ({len(fields)} fields)")
        return 0

    documents: dict[Path, dict] = {}
    for _label, path, data, holder in fields:
        holder["version"] = version
        documents[path] = data
    for path, data in documents.items():
        write_json(path, data)
    print(f"manifest versions set to {version} ({len(fields)} fields, {len(stale)} changed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
