#!/usr/bin/env python3
"""Tile pattern pieces onto printable A4 pages (SVG tiles + one PDF).

    python a4.py skirt/base/main                                  # by name, like run.py
    python a4.py generated/aldrich_tailored_skirt/base/main.svg   # by generated SVG
    python a4.py front back --profile kaavi                       # several, with a profile

For each piece rendered to ``generated/<path>/<name>.svg`` this writes
``generated/<path>/a4/<name>_a4_cover.svg``, one ``<name>_a4_<A1>.svg`` per
page (rows lettered, columns numbered), and ``<name>_a4.pdf`` with the cover
first. See render/a4_rendering.py for how the pages fit together.
The PDF needs ``pip install svglib reportlab``; without them only the SVG
tiles are written.
"""

import argparse
import os
import runpy
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from run import discover_targets, resolve_target  # noqa: E402

GENERATED_DIR = REPO_ROOT / "generated"

A4_OPTIONS = dict(
    orientation="auto",
    margin_mm=10,
    show_dashes=True,
    show_points=True,
    show_numbers=True,
    test_square_mm=50,
)


def svg_to_module(svg: str) -> str:
    path = Path(svg).resolve()
    try:
        rel = path.relative_to(GENERATED_DIR)
    except ValueError:
        print(f"{svg!r} is not inside {GENERATED_DIR}", file=sys.stderr)
        sys.exit(1)
    return str(rel.with_suffix("")).replace(os.sep, "/")


def capture_pieces(module: str) -> list:
    import render.svg_rendering as svg_rendering

    real_render_svg = svg_rendering.render_svg
    captured = []

    def capturing_render_svg(shapes, filename, *args, **kwargs):
        captured.append((shapes, Path(filename).resolve()))
        return real_render_svg(shapes, filename, *args, **kwargs)

    svg_rendering.render_svg = capturing_render_svg
    try:
        runpy.run_module(module, run_name="__main__", alter_sys=True)
    finally:
        svg_rendering.render_svg = real_render_svg
    return captured


def write_pdf(tiles: list, pdf_path: Path) -> bool:
    try:
        from reportlab.graphics import renderPDF
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        from svglib.svglib import svg2rlg
    except ImportError:
        return False

    pdf = canvas.Canvas(str(pdf_path), pagesize=A4)
    for tile in tiles:
        drawing = svg2rlg(str(tile))
        pdf.setPageSize((drawing.width, drawing.height))
        renderPDF.draw(drawing, pdf, 0, 0)
        pdf.showPage()
    pdf.save()
    return True


def tile_piece(shapes, svg_path: Path, profile: str) -> None:
    from render.a4_rendering import render_svg_a4_pages

    out_dir = svg_path.parent / "a4"
    stem = f"{svg_path.stem}_a4"

    for old in out_dir.glob(f"{stem}_*.svg"):
        old.unlink()

    title = f"{svg_path.relative_to(GENERATED_DIR).with_suffix('')} ({profile})"
    tiles = render_svg_a4_pages(
        shapes, base_filename=stem, output_dir=str(out_dir), title=title, **A4_OPTIONS
    )
    rel_dir = out_dir.relative_to(REPO_ROOT)
    print(f"  cover + {len(tiles) - 1} A4 page(s) in {rel_dir}/")

    pdf_path = out_dir / f"{stem}.pdf"
    if write_pdf(tiles, pdf_path):
        print(f"  PDF: {pdf_path.relative_to(REPO_ROOT)}")
    else:
        print("  PDF skipped: run `pip install svglib reportlab` to enable it")


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "targets",
        nargs="+",
        help="Pattern name/path/module (as for run.py) or a generated .svg file.",
    )
    parser.add_argument(
        "--profile",
        default=os.environ.get("PATTERN_PROFILE", "default"),
        help="Measurement profile name (utils/profiles/<name>.json)",
    )
    args = parser.parse_args()

    os.environ["PATTERN_PROFILE"] = args.profile
    os.chdir(REPO_ROOT)

    all_targets = discover_targets()
    count = 0
    for target in args.targets:
        wanted_svg = None
        if target.lower().endswith(".svg"):
            wanted_svg = Path(target).resolve()
            target = svg_to_module(target)
        module = resolve_target(target, all_targets)

        print(f"Running {module} (profile: {args.profile})...")
        pieces = capture_pieces(module)
        if wanted_svg is not None:
            pieces = [p for p in pieces if p[1] == wanted_svg] or pieces
        if not pieces:
            print(f"  {module} did not render anything", file=sys.stderr)
            return 1
        for shapes, svg_path in pieces:
            tile_piece(shapes, svg_path, args.profile)
            count += 1
        print()

    print(f"Generated A4 pages for {count} piece(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
