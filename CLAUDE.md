# CLAUDE.md

Generates sewing pattern blocks (Winifred Aldrich drafting methods) as
full-size SVGs, plus A4 print tiles and a PDF. Pure Python. There are no tests
and no build step. You check a change by rendering it and looking at the SVG.

## Commands

Run everything from the repo root. A virtualenv is at `.venv/`, using Python 3.14.

```bash
.venv/bin/python run.py --list                 # every renderable target
.venv/bin/python run.py                        # render all
.venv/bin/python run.py skirt/base/front       # one target (name, path or dotted module)
.venv/bin/python run.py front --profile kaavi  # with a measurement profile
.venv/bin/python a4.py skirt/base/main         # A4 tiles + PDF for a piece
```

- `run.py` finds targets by walking the package directories. Any non-`__init__`
  `.py` file whose source contains `render_svg(` is a target. It runs each one as
  `python -m <module>` in a subprocess, with `PATTERN_PROFILE` set.
- A name matches by exact module, then by unique suffix, then by unique substring.
  When a name is ambiguous (for example `front`), the command fails and lists the
  matching targets.
- `a4.py` runs the target in-process. It monkeypatches
  `render.svg_rendering.render_svg` to capture each piece's shapes, then tiles
  them with `render/a4_rendering.py`. The output goes to
  `generated/<path>/a4/<name>_a4_cover.svg`, one `<name>_a4_<A1>.svg` per
  non-blank page (rows lettered, columns numbered) and `<name>_a4.pdf`. Pages
  butt-join: the drawing is clipped to a hairline border, the margin is left
  blank for taping, and half-diamonds on shared edges show how pages line up.
  The PDF needs `svglib` and `reportlab`.
- Dependencies are `svgwrite` and `python-dotenv`, plus `svglib` and `reportlab`
  for the PDF. There is no requirements file.
- `generated/` is gitignored output.

## Architecture

**Measurements** (`utils/measurements.py`): this module loads
`utils/profiles/<PATTERN_PROFILE>.json` once, at import time, and exposes each
value as a module-level constant in mm. It also computes grading values that
depend on size, such as `distance_from_p14` and `distance_for_knee`. The profile
comes from the environment or `.env` and defaults to `default`.
- If you add a measurement, add it to **every** profile JSON *and* to
  `measurements.py`. A key missing from a profile raises `KeyError` on import.
- Because the profile is read at import time, `PATTERN_PROFILE` has to be set
  before any pattern module is imported. That is why `a4.py` sets it early.

**Points**: each block package computes all of its drafting points once, in its
`__init__.py`, and exposes them as `pts`:

| Package | Point builder | Prefix |
|---|---|---|
| `aldrich_close_fitting_bodice` | `utils/points.py` (supports `**overrides` of measurements) | `p` (`p12_1`, `p14a`, …) |
| `aldrich_tailored_skirt` | `aldrich_tailored_skirt/points.py` | `s` |
| `aldrich_tailored_trousers` | `aldrich_tailored_trousers/points.py` | `t` |
| `aldrich_tailored_trousers/jeans` | `jeans/points.py` (own constants for pocket/fly sizes) | `t` |

Point numbers follow the numbered steps in the Aldrich book, with letter and
underscore suffixes for derived points. `build_points()` returns its local
variables as a dict. It also adds `named_points`, which maps each label without
its prefix to the point, and the circle shape uses it to draw labelled dots. A
new point is picked up automatically as long as its variable name starts with
the package prefix.

**Shapes**: a piece is a list of tuples that `utils/shape_drawing.draw_shapes`
interprets:

```python
("line", a, b)                 # solid
("dash", a, b)                 # construction line (show_dashes)
("polyline", [pts...])
("curve", start, end, k)       # single cubic; k ~0.45
("french_curve", [pts...], k)  # Catmull-Rom-ish smooth curve through points; k ~6
("circle", {label: pt} | [pts], r?)  # point markers (show_points / show_numbers)
```

Coordinates are in mm, with y pointing down. `render_svg` sizes the SVG in mm
from the shape bounds. `get_bounds` only counts `line`, `dash` and `polyline`
shapes, so every piece needs at least one of them, and a curve that bulges past
those bounds can be clipped.

**Pattern script convention**: a target module defines `get_*_shapes()`. Inside
`if __name__ == "__main__":` it calls `render_svg(shapes, filename=str(generated_file("<same path as module>.svg")), show_dashes=..., show_points=..., show_numbers=...)`.
Keep the output path the same as the module path, because `a4.py` maps a `.svg`
file back to its module that way. Design variants under `designs/` import the
base `pts` and change them. For example, `one_dart_front.py` closes darts with
`utils/rotation.rotate_point` around a pivot point. Use `utils/geometry.arrange_in_row`
to lay several pieces out on one sheet, as the jeans `adaptation/` scripts do.

**Helpers**:
- `utils/geometry.py` has midpoints, intersections, reflection, the
  perpendicular offset, a point at a given distance along a line, segment
  division, french curve length, `move_shapes` and `arrange_in_row`.
- `utils/rotation.py` has `angle_between`, `rotate_point`, `rotate_shape` and
  `rotate_shapes`, which you use to close and transfer darts.

## Gotchas

- Keep f-strings compatible with Python versions before 3.12. Don't reuse the
  same quote character inside an f-string expression (see commit `aaf4635`).
- `utils/a4.py` is an older A4 script for the bodice only. Use the top-level
  `a4.py` instead.
- `julie_cole_stretch/` holds only stale `__pycache__`, with no source.
- When you change a pattern, check it by re-rendering the target and opening the
  SVG in `generated/`. For Fusion 360 imports, scale by `3.77957517575`.
