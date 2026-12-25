#!/usr/bin/env python3
"""Generate root compile_commands.json for CLion from an ESPHome dev build."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEV_YAML = REPO_ROOT / "dev" / "esphome-dev.yaml"
BUILD_DIR = REPO_ROOT / "dev" / ".esphome" / "build" / "mhi-rc-ex3-dev"
SRC_COMPILE_DB = BUILD_DIR / "build" / "compile_commands.json"
DST_COMPILE_DB = REPO_ROOT / "compile_commands.json"
COMPONENTS_DIR = REPO_ROOT / "components"
GENERATED_COMPONENTS_PREFIX = BUILD_DIR / "src" / "esphome" / "components"


def run_esphome_compile() -> None:
    cmd = [sys.executable, "-m", "esphome", "compile", str(DEV_YAML)]
    print(f"Running: {' '.join(cmd)}")
    subprocess.run(cmd, cwd=REPO_ROOT, check=True)


def remap_compile_commands() -> int:
    if not SRC_COMPILE_DB.is_file():
        raise FileNotFoundError(
            f"Expected {SRC_COMPILE_DB} to exist. Run without --skip-compile first."
        )

    entries = json.loads(SRC_COMPILE_DB.read_text(encoding="utf-8"))
    remapped = 0

    for entry in entries:
        file_path = Path(entry.get("file", ""))
        try:
            rel = file_path.relative_to(GENERATED_COMPONENTS_PREFIX)
        except ValueError:
            continue

        local_file = COMPONENTS_DIR / rel
        if not local_file.is_file():
            continue

        old_str = str(file_path)
        new_str = str(local_file)
        entry["file"] = new_str
        if "command" in entry:
            entry["command"] = entry["command"].replace(old_str, new_str)
        if "arguments" in entry:
            entry["arguments"] = [
                new_str if arg == old_str else arg for arg in entry["arguments"]
            ]
        remapped += 1

    DST_COMPILE_DB.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
    return remapped


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build the ESPHome dev config and generate root compile_commands.json for CLion."
    )
    parser.add_argument(
        "--skip-compile",
        action="store_true",
        help="Skip running 'esphome compile' and only regenerate compile_commands.json from the existing build.",
    )
    args = parser.parse_args()

    if not args.skip_compile:
        run_esphome_compile()

    remapped = remap_compile_commands()
    print(
        f"Wrote {DST_COMPILE_DB} ({remapped} component source file(s) mapped to {COMPONENTS_DIR})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
