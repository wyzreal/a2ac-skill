"""Validate a single A2AC base frame; optionally compare with a frozen exact wire frame."""
import argparse
import json
from pathlib import Path
import sys

from reference import parse


def read_frame(stream):
    raw = stream.read(16386)
    if raw.endswith(b"\n"):
        raw = raw[:-1]  # strip the file/stream record terminator, not wire content
    return raw


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--expect", type=Path, help="expected exact frame (not a semantic oracle)")
    p.add_argument("--symbol", action="append", default=[], help="registered literal symbol; may repeat")
    p.add_argument("--tag", action="append", default=[], help="negotiated canonical language tag; may repeat")
    p.add_argument("--peer", action="append", default=[], help="registered peer ID; may repeat")
    args = p.parse_args()
    opts = {k: v for k, v in (("symbols", args.symbol), ("tags", args.tag), ("peers", args.peer)) if v}
    try:
        raw = read_frame(sys.stdin.buffer)
        frame = parse(raw, **opts)
        if args.expect:
            with args.expect.open("rb") as stream:
                expected = read_frame(stream)
            parse(expected, **opts)
            if raw != expected:
                print(json.dumps({"result": "wire_mismatch", "id": frame["id"]}))
                return 3
        print(json.dumps({"result": "wire_match" if args.expect else "syntax_valid",
                          "id": frame["id"], "reply":frame["reply"], "op":frame["op"]}))
        return 0
    except (ValueError, OSError, UnicodeError):
        print(json.dumps({"result":"invalid_or_unreadable"}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

