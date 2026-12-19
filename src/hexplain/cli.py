"""Command-line interface for hexplain."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import HexReport, encode_text, explain, render

_MAX_FILE_BYTES = 4096


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hexplain",
        description=(
            "Explain a hexadecimal string in plain language: is it valid, "
            "what text/file/color/number it could be, and how to fix it "
            "when it is malformed. English/Indonesian, zero dependencies."
        ),
    )
    parser.add_argument(
        "hex",
        nargs="?",
        help='hex string to explain, e.g. "48656c6c6f" or "#ff8800"',
    )
    parser.add_argument(
        "--text",
        metavar="TEXT",
        help="encode TEXT to hex instead of explaining hex",
    )
    parser.add_argument(
        "--file",
        metavar="PATH",
        help="explain the first bytes of a file (magic-byte check)",
    )
    parser.add_argument("--json", action="store_true", help="print JSON")
    parser.add_argument(
        "--lang",
        choices=["en", "id"],
        default="en",
        help="report language: en (default) or id (Bahasa Indonesia)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="quiet check for scripts/CI: exit 0 if valid, 1 if not",
    )
    parser.add_argument(
        "--version", action="version", version=f"hexplain {__version__}"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.text is not None:
        encoded = encode_text(args.text)
        if args.json:
            print(json.dumps({"text": args.text, "hex": encoded}))
        else:
            print(encoded)
        return 0

    if args.file:
        try:
            data = Path(args.file).read_bytes()[:_MAX_FILE_BYTES]
        except OSError as exc:
            print(f"hexplain: cannot read {args.file}: {exc.strerror}", file=sys.stderr)
            return 2
        report = HexReport(original=args.file, valid=True, data=data)
        report.notes.append(f"first {len(data)} bytes of the file")
    elif args.hex is not None:
        report = explain(args.hex)
    else:
        build_parser().print_help()
        return 2

    if args.check:
        return 0 if report.valid else 1
    if args.json:
        print(json.dumps(report.as_dict(), indent=2, ensure_ascii=False))
    else:
        print(render(report, lang=args.lang))
    return 0 if report.valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
