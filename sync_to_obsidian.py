#!/usr/bin/env python3
"""
Sync generated markdown files to Obsidian vault.

Usage:
    python sync_to_obsidian.py                    # Sync all summary files
    python sync_to_obsidian.py <specific_file.md> # Sync specific file
"""

import os
import shutil
import sys
from pathlib import Path

# Try to import from config.py, fallback to default or env var
try:
    from config import OBSIDIAN_VAULT
    OBSIDIAN_VAULT = Path(OBSIDIAN_VAULT)
except ImportError:
    # Fallback to environment variable or default
    OBSIDIAN_VAULT = Path(os.environ.get("OBSIDIAN_VAULT", "~/Documents/obsidian vault")).expanduser()

SOURCE_DIR = Path("output/summary")


def sync_to_obsidian(source_file: Path = None):
    """
    Sync markdown file(s) to Obsidian vault.

    Args:
        source_file: Specific file to sync, or None to sync all
    """
    if not OBSIDIAN_VAULT.exists():
        print(f"❌ Error: Obsidian vault not found at: {OBSIDIAN_VAULT}")
        print("Please update OBSIDIAN_VAULT in this script.")
        return False

    if not SOURCE_DIR.exists():
        print(f"❌ Error: Source directory not found: {SOURCE_DIR}")
        return False

    # Determine files to sync
    if source_file:
        files = [source_file] if source_file.exists() else []
    else:
        files = list(SOURCE_DIR.glob("*.md"))

    if not files:
        print("📭 No markdown files found to sync.")
        return False

    # Sync each file
    synced_count = 0
    for src in files:
        dst = OBSIDIAN_VAULT / src.name

        try:
            shutil.copy2(src, dst)
            print(f"✅ Synced: {src.name}")
            synced_count += 1
        except Exception as e:
            print(f"❌ Failed to sync {src.name}: {e}")

    print(f"\n📊 Summary: {synced_count}/{len(files)} files synced to Obsidian vault")
    return synced_count > 0


def main():
    if len(sys.argv) > 1:
        # Sync specific file
        source_file = Path(sys.argv[1])
        if not source_file.is_absolute():
            source_file = SOURCE_DIR / source_file.name
        sync_to_obsidian(source_file)
    else:
        # Sync all files
        sync_to_obsidian()


if __name__ == "__main__":
    main()
