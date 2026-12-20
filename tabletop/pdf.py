"""PDF tools: print a game's HTML with headless Chrome, make a PDF from markdown, and check a print."""

import glob
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from . import ROOT
from .core import resolve_game_dir

MAC_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def find_chrome():
    env = os.environ.get("CHROME")
    if env:
        return env
    if os.path.exists(MAC_CHROME):
        return MAC_CHROME
    found = shutil.which("google-chrome") or shutil.which("chromium")
    if not found:
        raise SystemExit("Chrome not found. Set $CHROME to a Chrome or Chromium binary.")
    return found


def chrome_print(url, out):
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [find_chrome(), "--headless", "--no-pdf-header-footer", f"--print-to-pdf={out}", url]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not out.exists():
        raise SystemExit(f"Chrome failed ({r.returncode}):\n{r.stderr}")
    return out


def _game_files(game_dir):
    """Return (html filename, pdf filename) from the engine when it exists, else by the folder name."""
    slug = game_dir.name
    if (game_dir / "engine" / "__init__.py").exists():
        from .loader import load_game

        m = load_game(game_dir)
        return m.HTML, m.PDF
    return f"{slug}.html", f"{slug}.pdf"


def game_pdf(game, only=None, out=None):
    game_dir = resolve_game_dir(game)
    html_name, pdf_name = _game_files(game_dir)
    url = (game_dir / html_name).as_uri()
    if only:
        url += "#only=" + only
        default = ROOT / "tmp" / "print" / f"{game_dir.name}-cards.pdf"
    else:
        default = game_dir / pdf_name
    out = Path(out) if out else default
    chrome_print(url, out)
    print(out)
    return out


def md_pdf(md, out=None):
    md = Path(md).resolve()
    if not shutil.which("pandoc"):
        raise SystemExit("install pandoc (brew install pandoc)")
    first = next((ln.lstrip("# ").strip() for ln in md.read_text().splitlines() if ln.startswith("#")), md.stem)
    build = ROOT / "tmp" / "print"
    build.mkdir(parents=True, exist_ok=True)
    html = build / f"{md.stem}.html"
    r = subprocess.run(
        ["pandoc", str(md), "-f", "gfm", "-s", "--embed-resources", "-c", str(ROOT / "tabletop" / "doc.css"),
         "--metadata", f"pagetitle={first}", "-o", str(html)],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        raise SystemExit(f"pandoc failed:\n{r.stderr}")
    out = Path(out) if out else build / f"{md.stem}.pdf"
    chrome_print(html.as_uri(), out)
    print(out)
    return out


def cmd_pdf(args):
    if args.game.endswith(".md"):
        md_pdf(args.game, args.out)
    else:
        game_pdf(args.game, args.only, args.out)
    return 0


def _suffix(path):
    m = re.search(r"(\d+)\.png$", path)
    return int(m.group(1)) if m else 0


def _pngs(directory, prefix):
    return sorted(glob.glob(str(directory / f"{prefix}-*.png")), key=_suffix)


def _pages(pdf):
    r = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"pdftotext failed:\n{r.stderr}")
    pages = r.stdout.split("\f")
    if pages and not pages[-1].strip():
        pages.pop()
    return pages


def _render(pdf, directory, prefix, dpi, extra=()):
    subprocess.run(["pdftoppm", "-r", str(dpi), "-png", *extra, str(pdf), str(directory / prefix)], check=True)
    return _pngs(directory, prefix)


def cmd_check(args):
    game_dir = resolve_game_dir(args.game)
    slug = game_dir.name
    html_name, pdf_name = _game_files(game_dir)
    pdf = game_dir / pdf_name
    failed = False

    pages = _pages(pdf)
    bad = [i + 1 for i, p in enumerate(pages) if "OVERFLOW" in p]
    if bad:
        print("FAIL: OVERFLOW on page(s) " + ", ".join(map(str, bad)))
        failed = True
    else:
        print(f"ok: no OVERFLOW flags in {len(pages)} pages")

    if (game_dir / "engine" / "__init__.py").exists():
        from .loader import load

        module, game = load(game_dir)
        text = game.handout()
        hits = []
        for term, fix in module.BANNED_TERMS.items():
            for m in re.finditer(r"\b" + re.escape(term) + r"\b", text, re.IGNORECASE):
                line = text[: m.start()].count("\n") + 1
                hits.append(f"  handout line {line}: '{m.group(0)}' ({fix})")
        if hits:
            print("FAIL: banned terms in the handout:")
            print("\n".join(hits))
            failed = True
        else:
            print("ok: no banned terms in the handout")
    else:
        print("note: no engine yet, so the banned-term check is skipped")

    out = ROOT / "tmp" / "print-check" / slug
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    pngs = _render(pdf, out, "p", 60)
    rules = _render(pdf, out, "rules", 110, extra=("-f", "1", "-l", "1"))
    sheet = out / "sheet.png"
    subprocess.run(["magick", "montage", *pngs, "-tile", "3x", "-geometry", "+6+6", str(sheet)], check=True)
    print("images to look at:")
    for p in [str(sheet), *rules]:
        print("  " + p)
    for p in pngs:
        print("  " + p)

    if args.against:
        failed |= _compare(pdf, Path(args.against), out)
    return 1 if failed else 0


def _compare(new_pdf, old_pdf, out):
    new_dir, old_dir = out / "new", out / "old"
    new_dir.mkdir()
    old_dir.mkdir()
    new = _render(new_pdf, new_dir, "n", 80)
    old = _render(old_pdf, old_dir, "o", 80)
    differs = False
    if len(new) != len(old):
        print(f"FAIL: page count differs: new {len(new)}, old {len(old)}")
        differs = True
    total = 0
    for i, (a, b) in enumerate(zip(new, old), 1):
        r = subprocess.run(["magick", "compare", "-metric", "AE", a, b, "null:"], capture_output=True, text=True)
        m = re.match(r"\s*([\d.e+]+)", r.stderr)
        count = int(float(m.group(1))) if m else -1
        if r.returncode != 0 or count != 0:
            differs = True
            print(f"  page {i}: {count} pixels differ" if count >= 0 else f"  page {i}: compare failed: {r.stderr.strip()}")
            total += max(count, 0)
    if differs:
        print(f"FAIL: the PDFs differ against {old_pdf}")
    else:
        print(f"ok: 0 differing pixels on all {len(new)} pages against {old_pdf}")
    return differs
