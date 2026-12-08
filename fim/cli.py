import argparse
import json
import logging
import os
import sys
from pathlib import Path

from . import baseline
from .alert import send_telegram
from .compare import compare
from .hasher import scan

DEFAULT_IGNORE = [".git", "__pycache__", "*.pyc", "*.tmp"]


def fail(message):
    send_telegram(f"FIM error: {message}")
    print(f"Error: {message}")
    return 2


def main(argv=None):
    p = argparse.ArgumentParser(prog="fim", description="File Integrity Monitor")
    p.add_argument("command", choices=["init", "check", "update"])
    p.add_argument("folder")
    p.add_argument("--baseline", default="baseline.json")
    p.add_argument("--log", default="fim.log")
    p.add_argument("--ignore", action="append", default=[], help="pattern (init only)")
    p.add_argument("--json", action="store_true", help="print results as JSON")
    args = p.parse_args(argv)

    key = os.getenv("FIM_KEY")
    if not key:
        p.error("set the FIM_KEY environment variable")
    root = Path(args.folder).resolve()
    if not root.is_dir():
        return fail(f"Folder not found: {root}")

    try:
        if args.command == "init":
            if Path(args.baseline).exists():
                raise ValueError("Baseline already exists; use 'update'")
            old = {"root": str(root), "ignore": DEFAULT_IGNORE + args.ignore, "files": {}}
        else:
            old = baseline.load(args.baseline, key)
            if old["root"] != str(root):
                raise ValueError("Baseline belongs to a different folder")
    except (ValueError, OSError) as e:
        return fail(e)

    files, errors = scan(root, old["ignore"], [args.baseline, args.log])
    changes = compare(old["files"], files, errors)
    lines = [f"{kind.upper()}: {n}" for kind, names in changes.items() for n in names]
    logging.basicConfig(filename=args.log, level=logging.INFO,
                        format="%(asctime)s %(message)s", force=True)

    if args.command != "init":
        for line in lines:
            logging.info(line)
        if args.json:
            print(json.dumps(changes))
        else:
            print("\n".join(lines) or "No changes detected.")

    if args.command == "check":
        if lines:
            send_telegram(f"Changes in {root}\n" + "\n".join(lines))
        return 1 if lines else 0

    if errors:
        return fail("Baseline not saved. Unreadable: " + ", ".join(errors))
    baseline.save(args.baseline, {**old, "files": files}, key)
    logging.info("%s: baseline saved (%d files)", args.command, len(files))
    print(f"Baseline saved ({len(files)} files).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
