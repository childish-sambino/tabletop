"""Command line entry point: python3 -m tabletop <command>."""

import argparse
import os
import sys


def build_parser():
    p = argparse.ArgumentParser(prog="tabletop", description="Design, playtest, balance, and print homemade games.")
    sub = p.add_subparsers(dest="cmd", required=True)

    pdf = sub.add_parser("pdf", help="print a game's HTML to PDF, or a markdown file to PDF")
    pdf.add_argument("game", help="a game folder name or path, or a .md file")
    pdf.add_argument("--only", help="comma-separated card ids: print only those cards")
    pdf.add_argument("--out", help="output path")
    pdf.set_defaults(func="pdf")

    ref = sub.add_parser("ref", help="referee a game turn by turn")
    ref.add_argument("game")
    ref.add_argument("action", choices=["new", "view", "act", "log"])
    ref.add_argument("name", help="the game's name (its state file)")
    ref.add_argument("text", nargs="?", help="act: the action text, in quotes")
    ref.add_argument("--sides", help="new: comma-separated sides, such as driver ids")
    ref.add_argument("--options", help="new: JSON, such as '{\"track\":\"silverstone\"}'")
    ref.add_argument("--seed", type=int, help="new: seed (random by default)")
    ref.add_argument("--seat", type=int, help="view and act: player number, 1-based")
    ref.add_argument("--private", action="store_true", help="log: include private events")
    ref.add_argument("--dir", help="where state files live (default tmp/playtest/<game>)")
    ref.set_defaults(func="ref")

    sim = sub.add_parser("sim", help="play one bot game with logging and print the log")
    sim.add_argument("game")
    sim.add_argument("--sides", required=True)
    sim.add_argument("--options")
    sim.add_argument("--bots", default="heuristic,heuristic")
    sim.add_argument("--seed", type=int, default=1)
    sim.set_defaults(func="sim")

    sw = sub.add_parser("sweep", help="play many bot games per matchup and report fairness")
    sw.add_argument("game")
    sw.add_argument("--bots", default="heuristic,heuristic", help="two bot names, such as heuristic,random or mc8,heuristic")
    sw.add_argument("--n", type=int, default=2000, help="games per matchup")
    sw.add_argument("--seed", type=int, default=1)
    sw.add_argument("--jobs", type=int, default=os.cpu_count())
    sw.add_argument("--data", help="card data file to use instead of the game's own")
    sw.add_argument("--only", help="only matchups whose key contains this text")
    sw.add_argument("--out", help="where to write the JSON (default tmp/balance/)")
    sw.set_defaults(func="sweep")

    hand = sub.add_parser("handout", help="print the rules and card text player agents read")
    hand.add_argument("game")
    hand.set_defaults(func="handout")

    chk = sub.add_parser("check", help="look for overflow and banned words, make a contact sheet, and compare PDFs")
    chk.add_argument("game")
    chk.add_argument("--against", help="an older PDF to compare page by page")
    chk.set_defaults(func="check")
    return p


def _handout(args):
    from .loader import load

    _, game = load(args.game)
    print(game.handout(), end="")
    return 0


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.func == "ref":
        from .referee import cmd_ref as fn
    elif args.func == "sim":
        from .balance import cmd_sim as fn
    elif args.func == "sweep":
        from .balance import cmd_sweep as fn
    elif args.func == "handout":
        return _handout(args)
    elif args.func == "pdf":
        from .pdf import cmd_pdf as fn
    elif args.func == "check":
        from .pdf import cmd_check as fn
    return fn(args)


if __name__ == "__main__":
    sys.exit(main())
