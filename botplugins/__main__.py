import argparse
import json
import os
import sys

from . import DEFAULTS, MAX_BYTES, parse, plan, verify


def main():
    parser = argparse.ArgumentParser(description="Preview GitHub label suggestions")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    for mode in ("preview", "webhook"):
        cmd = sub.add_parser(mode)
        cmd.add_argument("event", choices=["issues", "pull_request"])
        cmd.add_argument("file", help="JSON file or - for stdin")
        cmd.add_argument("--repo", required=True)
        cmd.add_argument("--disable", action="append", default=[])
    args = parser.parse_args()
    if args.command == "list":
        for rule in DEFAULTS:
            print(f"{rule.name:16} {rule.label:20} {rule.reason}")
        return 0
    try:
        if args.file == "-":
            raw = sys.stdin.buffer.read(MAX_BYTES + 1)
        else:
            with open(args.file, "rb") as stream:
                raw = stream.read(MAX_BYTES + 1)
        if args.command == "webhook":
            verify(raw, os.getenv("WEBHOOK_SECRET", "").encode(),
                   os.getenv("WEBHOOK_SIGNATURE"))
        result = plan(args.event, parse(raw), args.repo, disabled=args.disable)
    except PermissionError:
        print("Access denied", file=sys.stderr)
        return 3
    except (ValueError, OSError, RecursionError):
        print("Invalid input or configuration", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
