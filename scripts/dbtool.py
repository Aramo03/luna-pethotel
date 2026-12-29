"""Back up and restore the SQLite database inside the data volume."""
import os
import sqlite3
import sys
from pathlib import Path

DB = Path("/data/db.sqlite3")
BACKUPS = Path("/data/backups")


def copy(source_path, target_path):
    source = sqlite3.connect(source_path)
    target = sqlite3.connect(target_path)
    try:
        source.backup(target)
    finally:
        target.close()
        source.close()


def main(command, arg):
    BACKUPS.mkdir(mode=0o700, exist_ok=True)
    os.umask(0o077)
    if command == "backup":
        if DB.exists():
            copy(DB, BACKUPS / f"{arg}.sqlite3")
            print(f"Database backup saved: {arg}.sqlite3")
    elif command == "restore":
        backup = BACKUPS / f"{arg}.sqlite3"
        if backup.exists():
            copy(backup, DB)
            print(f"Database restored from {arg}.sqlite3")
    elif command == "prune":
        files = sorted(BACKUPS.glob("*.sqlite3"), key=lambda path: path.stat().st_mtime, reverse=True)
        for old in files[int(arg):]:
            old.unlink()
    else:
        sys.exit(f"Unknown command: {command}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
