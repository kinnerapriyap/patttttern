# Patttttern

Generates pattern SVG and PDF files.

## Setup

Install dependencies:

```bash
pip install svgwrite python-dotenv
```

## Run Guide

Always run from the project root, using `run.py` — it finds pattern scripts
for you, so you don't need to remember `python -m package.module` paths.

Render everything:

```bash
python run.py
```

Render just one piece — by name, if it's unambiguous:

```bash
python run.py front
```

Or by path/dotted module, when the name alone is ambiguous (there are
several `front.py` files) or you just want to be explicit:

```bash
python run.py aldrich_close_fitting_bodice/base/front.py
python run.py aldrich_close_fitting_bodice.base.front
```

Render several at once:

```bash
python run.py front back
```

See every available target:

```bash
python run.py --list
```

If a name matches more than one target, `run.py` lists the matches so you
can be more specific (e.g. `no_dart_flare_shorts/front` instead of `front`).

## A4 printing

Tile a piece onto A4 pages with `a4.py`. Give it a pattern the same way as
`run.py` (name, path, or dotted module), or the generated `.svg` file:

```bash
python a4.py skirt/base/main
python a4.py generated/aldrich_tailored_skirt/base/main.svg
python a4.py front back --profile <name>
```

It re-renders the piece with the chosen profile, then writes the pages and a
combined PDF next to the full-size SVG:

```
generated/aldrich_tailored_skirt/base/a4/main_a4_cover.svg
generated/aldrich_tailored_skirt/base/a4/main_a4_A1.svg ...
generated/aldrich_tailored_skirt/base/a4/main_a4.pdf
```

The first page is a cover with a map of the pages, a 50 mm test square and
the assembly steps. Pages are labelled like a map: rows are letters and
columns are numbers. Pages with nothing on them are left out, and portrait or
landscape is chosen to use fewer sheets.

To put it together:

1. Print at 100% / "Actual size" and check the test square.
2. Each page has a thin border line around the drawing. Where the margin says
   "cut on the line", cut along the border line.
3. Lay that cut edge on the next page's border line so the half-diamonds make
   whole diamonds, and tape it. The uncut margin underneath holds the tape.

The drawing never repeats across pages, so the lines meet exactly at the cut.

Old pages for that piece are removed first, since a size change can change
the page grid. The PDF needs `pip install svglib reportlab`; without them
only the SVG pages are written.

## Measurement profiles

Body measurements live in `utils/profiles/<name>.json`, one file per person.
`utils/measurements.py` loads the profile named by the `PATTERN_PROFILE`
environment variable (default `"default"`).

Set which profile to use by default by copying `.env.example` to `.env`
and editing `PATTERN_PROFILE` — `.env` is gitignored, so it's your local
setting only. It can still be overridden per command with `--profile`:

```bash
python run.py --profile <name>
python run.py front --profile <name>
```

Add a new person by copying `utils/profiles/default.json` to
`utils/profiles/<name>.json` and editing the values.

## Scale for Autodesk Fusion 360

After importing the generated svg, scale by `3.77957517575`.