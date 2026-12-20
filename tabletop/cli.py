"""Command line entry point: python3 -m tabletop <command>."""

import argparse
import sys


def build_parser():
    p = argparse.ArgumentParser(prog="tabletop", description="Design, playtest, balance, and print homemade games.")
    sub = p.add_subparsers(dest="cmd", required=True)

    pdf = sub.add_parser("pdf", help="print a game's HTML to PDF, or a markdown file to PDF")
    pdf.add_argument("game", help="a game folder name or path, or a .md file")
    pdf.add_argument("--only", help="comma-separated card ids: print only those cards")
    pdf.add_argument("--out", help="output path")
    pdf.set_defaults(func="pdf")

    chk = sub.add_parser("check", help="look for overflow and banned words, make a contact sheet, and compare PDFs")
    chk.add_argument("game")
    chk.add_argument("--against", help="an older PDF to compare page by page")
    chk.set_defaults(func="check")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.func == "pdf":
        from .pdf import cmd_pdf as fn
    elif args.func == "check":
        from .pdf import cmd_check as fn
    return fn(args)


if __name__ == "__main__":
    sys.exit(main())
