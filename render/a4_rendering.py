import math
import os

import svgwrite

from utils.shape_drawing import _curve_controls, draw_shapes, french_curve_segments

LINE_STYLE = {"stroke": "black", "stroke_width": 0.6, "fill": "none"}
DASH_STYLE = {
    "stroke": "black",
    "stroke_width": 0.3,
    "fill": "none",
    "stroke_dasharray": "5,5",
}
POINT_TEXT_STYLE = {"fill": "black", "font_size": 8}

BORDER_STYLE = {"stroke": "black", "stroke_width": 0.25, "fill": "none"}
DIAMOND_STYLE = {"stroke": "black", "stroke_width": 0.25, "fill": "#c8c8c8"}
MARGIN_TEXT = {"fill": "#555555", "font_size": 3, "font_family": "Helvetica"}
MATCH_TEXT = {"fill": "black", "font_size": 3.5, "font_family": "Helvetica"}
CELL_LABEL = {
    "fill": "#dddddd",
    "font_size": 40,
    "font_family": "Helvetica",
    "font_weight": "bold",
    "text_anchor": "middle",
}

DIAMOND_MM = 5
BEZIER_STEPS = 16


class _Into:

    def __init__(self, dwg, parent):
        self._dwg = dwg
        self._parent = parent

    def add(self, element):
        return self._parent.add(element)

    def __getattr__(self, name):
        return getattr(self._dwg, name)




def _bezier_points(p0, c1, c2, p3):
    out = []
    for i in range(BEZIER_STEPS + 1):
        t = i / BEZIER_STEPS
        u = 1 - t
        out.append(
            tuple(
                u**3 * p0[j] + 3 * u * u * t * c1[j] + 3 * u * t * t * c2[j] + t**3 * p3[j]
                for j in (0, 1)
            )
        )
    return out


def _box(points):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def _segment_boxes(shapes, show_dashes, show_points):
    for shape in shapes:
        kind = shape[0]
        if kind == "line" or (kind == "dash" and show_dashes):
            yield _box(shape[1:3])
        elif kind == "polyline":
            pts = shape[1]
            for a, b in zip(pts, pts[1:]):
                yield _box([a, b])
        elif kind in ("curve", "french_curve"):
            if kind == "curve":
                _, start, end, k = shape
                segments = [(start, *_curve_controls(start, end, k), end)]
            else:
                segments = french_curve_segments(shape[1], shape[2])
            for seg in segments:
                traced = _bezier_points(*seg)
                for a, b in zip(traced, traced[1:]):
                    yield _box([a, b])
        elif kind == "circle" and show_points:
            points = shape[1]
            r = shape[-1] if isinstance(shape[-1], (int, float)) else 1
            for p in points.values() if isinstance(points, dict) else points:
                yield (p[0] - r, p[1] - r, p[0] + r, p[1] + r)


class _Grid:

    def __init__(self, boxes, page_w, page_h, margin, padding):
        self.page_w, self.page_h, self.margin = page_w, page_h, margin
        self.cell_w = page_w - 2 * margin
        self.cell_h = page_h - 2 * margin
        if self.cell_w <= 0 or self.cell_h <= 0:
            raise ValueError("Margins are too large for the selected page size.")

        minx = min(b[0] for b in boxes) - padding
        miny = min(b[1] for b in boxes) - padding
        maxx = max(b[2] for b in boxes) + padding
        maxy = max(b[3] for b in boxes) + padding

        self.cols = max(1, math.ceil((maxx - minx) / self.cell_w))
        self.rows = max(1, math.ceil((maxy - miny) / self.cell_h))
        self.x0 = minx - (self.cols * self.cell_w - (maxx - minx)) / 2
        self.y0 = miny - (self.rows * self.cell_h - (maxy - miny)) / 2

        self.used = set()
        for b in boxes:
            c_lo, c_hi = self._span(b[0], b[2], self.x0, self.cell_w, self.cols)
            r_lo, r_hi = self._span(b[1], b[3], self.y0, self.cell_h, self.rows)
            for r in range(r_lo, r_hi + 1):
                for c in range(c_lo, c_hi + 1):
                    self.used.add((r, c))

    @staticmethod
    def _span(lo, hi, origin, size, count):
        first = int((lo - origin) // size)
        last = int((hi - origin) // size)
        return max(0, first), min(count - 1, last)

    def cell(self, r, c):
        return self.x0 + c * self.cell_w, self.y0 + r * self.cell_h

    @staticmethod
    def label(r, c):
        return f"{chr(ord('A') + r)}{c + 1}"

    def pages(self):
        return sorted(self.used)




def _join_marks(dwg, grid, r, c):
    x, y = grid.cell(r, c)
    w, h = grid.cell_w, grid.cell_h
    d = DIAMOND_MM

    for dr, dc in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        if (r + dr, c + dc) not in grid.used:
            continue
        other = grid.label(r + dr, c + dc)
        if dc:
            ex = x + w if dc > 0 else x
            inward = -1 if dc > 0 else 1
            for ey in (y + h / 3, y + 2 * h / 3):
                dwg.add(dwg.polygon([(ex, ey - d), (ex + inward * d, ey), (ex, ey + d)], **DIAMOND_STYLE))
                anchor = "end" if dc > 0 else "start"
                dwg.add(dwg.text(other, insert=(ex + inward * (d + 1.5), ey + 1.2), text_anchor=anchor, **MATCH_TEXT))
        else:
            ey = y + h if dr > 0 else y
            inward = -1 if dr > 0 else 1
            for ex in (x + w / 3, x + 2 * w / 3):
                dwg.add(dwg.polygon([(ex - d, ey), (ex, ey + inward * d), (ex + d, ey)], **DIAMOND_STYLE))
                ty = ey + inward * (d + 2) + (1.2 if inward > 0 else 0)
                dwg.add(dwg.text(other, insert=(ex, ty), text_anchor="middle", **MATCH_TEXT))


def _margin_notes(dwg, grid, r, c, header):
    x, y = grid.cell(r, c)
    w, h = grid.cell_w, grid.cell_h
    m = grid.margin
    off = m - 3.5

    dwg.add(dwg.text(header, insert=(x, y - off), **MARGIN_TEXT))

    def side_text(text, cx, cy, angle):
        dwg.add(
            dwg.text(
                text,
                insert=(cx, cy),
                text_anchor="middle",
                transform=f"rotate({angle} {cx} {cy})",
                **MARGIN_TEXT,
            )
        )

    if (r, c + 1) in grid.used:
        side_text("cut on the line", x + w + off - 1, y + h / 2, 90)
    if (r + 1, c) in grid.used:
        side_text("cut on the line", x + w / 2, y + h + off + 1, 0)
    if (r, c - 1) in grid.used:
        side_text(f"{grid.label(r, c - 1)} goes on top", x - off + 1, y + h / 2, -90)
    if (r - 1, c) in grid.used:
        note = f"{grid.label(r - 1, c)} goes on top"
        dwg.add(dwg.text(note, insert=(x + w, y - off), text_anchor="end", **MARGIN_TEXT))


def _render_tile(path, shapes, grid, r, c, header, show_dashes, show_points, show_numbers):
    x, y = grid.cell(r, c)
    m = grid.margin
    dwg = svgwrite.Drawing(
        path,
        size=(f"{grid.page_w}mm", f"{grid.page_h}mm"),
        viewBox=f"{x - m} {y - m} {grid.page_w} {grid.page_h}",
        profile="full",
    )
    clip = dwg.defs.add(dwg.clipPath(id="cell"))
    clip.add(dwg.rect(insert=(x, y), size=(grid.cell_w, grid.cell_h)))

    label = grid.label(r, c)
    dwg.add(dwg.text(label, insert=(x + grid.cell_w / 2, y + grid.cell_h / 2 + 14), **CELL_LABEL))
    _join_marks(dwg, grid, r, c)

    group = dwg.add(dwg.g(clip_path="url(#cell)"))
    draw_shapes(
        _Into(dwg, group),
        shapes,
        show_dashes=show_dashes,
        show_points=show_points,
        show_numbers=show_numbers,
        style=LINE_STYLE,
        dash_style=DASH_STYLE,
        text_style=POINT_TEXT_STYLE,
    )

    dwg.add(dwg.rect(insert=(x, y), size=(grid.cell_w, grid.cell_h), **BORDER_STYLE))
    _margin_notes(dwg, grid, r, c, header)
    dwg.save()



INSTRUCTIONS = [
    "1. Print at 100% / \"Actual size\". Don't use \"Fit to page\".",
    "2. Check the test square measures 50 mm each way.",
    "3. Lay the pages out by their labels, as in the map above:",
    "   rows are letters, columns are numbers.",
    "4. Where a margin says \"cut on the line\", cut along the",
    "   border line. Leave the other margins on.",
    "5. Lay each cut edge on the next page's border line so the",
    "   half-diamonds make whole ones and the labels match. Tape.",
]


def _render_cover(path, shapes, grid, title, page_count, test_square_mm, show_dashes):
    page_w, page_h = 210, 297
    dwg = svgwrite.Drawing(
        path,
        size=(f"{page_w}mm", f"{page_h}mm"),
        viewBox=f"0 0 {page_w} {page_h}",
        profile="full",
    )
    font = {"font_family": "Helvetica", "fill": "black"}
    dwg.add(dwg.text(title, insert=(15, 20), font_size=6, font_weight="bold", **font))
    orientation = "landscape" if grid.page_w > grid.page_h else "portrait"
    dwg.add(
        dwg.text(
            f"{page_count} {orientation} A4 pages follow this cover",
            insert=(15, 27),
            font_size=3.5,
            **font,
        )
    )

    area_x, area_y, area_w, area_h = 15, 34, 180, 170
    grid_w, grid_h = grid.cols * grid.cell_w, grid.rows * grid.cell_h
    s = min(area_w / grid_w, area_h / grid_h)
    ox = area_x + (area_w - s * grid_w) / 2
    oy = area_y + (area_h - s * grid_h) / 2

    def to_page(px, py):
        return ox + s * (px - grid.x0), oy + s * (py - grid.y0)

    for r in range(grid.rows):
        for c in range(grid.cols):
            cx, cy = to_page(*grid.cell(r, c))
            used = (r, c) in grid.used
            style = (
                {"stroke": "#888888", "stroke_width": 0.3, "fill": "#f2f2f2"}
                if used
                else {"stroke": "#cccccc", "stroke_width": 0.2, "fill": "none", "stroke_dasharray": "1,1"}
            )
            dwg.add(dwg.rect(insert=(cx, cy), size=(s * grid.cell_w, s * grid.cell_h), **style))
            if used:
                size = min(8, s * grid.cell_h / 3)
                dwg.add(
                    dwg.text(
                        grid.label(r, c),
                        insert=(cx + s * grid.cell_w / 2, cy + s * grid.cell_h / 2 + size / 3),
                        font_size=size,
                        text_anchor="middle",
                        font_family="Helvetica",
                        fill="#aaaaaa",
                    )
                )

    group = dwg.add(dwg.g(transform=f"matrix({s} 0 0 {s} {ox - s * grid.x0} {oy - s * grid.y0})"))
    draw_shapes(
        _Into(dwg, group),
        shapes,
        show_dashes=show_dashes,
        show_points=False,
        show_numbers=False,
        style={"stroke": "black", "stroke_width": 0.35 / s, "fill": "none"},
        dash_style={"stroke": "black", "stroke_width": 0.2 / s, "fill": "none", "stroke_dasharray": f"{1.5 / s},{1.5 / s}"},
    )

    tx, ty = 15, 222
    dwg.add(dwg.rect(insert=(tx, ty), size=(test_square_mm, test_square_mm), stroke="black", stroke_width=0.4, fill="none"))
    dwg.add(
        dwg.text(
            f"{test_square_mm:g} mm",
            insert=(tx + test_square_mm / 2, ty + test_square_mm / 2 + 1.5),
            font_size=4.5,
            text_anchor="middle",
            **font,
        )
    )
    dwg.add(dwg.text("Test square", insert=(tx, ty - 2.5), font_size=3.5, **font))

    ix = tx + test_square_mm + 10
    for i, line in enumerate(INSTRUCTIONS):
        dwg.add(dwg.text(line, insert=(ix, ty + 3 + i * 5.5), font_size=3.5, **font))

    dwg.save()




def render_svg_a4_pages(
    shapes,
    base_filename="pattern_a4",
    output_dir=".",
    title=None,
    page_size_mm=(210, 297),
    orientation="auto",
    margin_mm=10,
    padding_mm=5,
    show_dashes=True,
    show_points=True,
    show_numbers=True,
    test_square_mm=50,
):
    boxes = list(_segment_boxes(shapes, show_dashes, show_points))
    short, long_ = sorted(page_size_mm)
    portrait = _Grid(boxes, short, long_, margin_mm, padding_mm)
    landscape = _Grid(boxes, long_, short, margin_mm, padding_mm)
    if orientation == "portrait":
        grid = portrait
    elif orientation == "landscape":
        grid = landscape
    else:
        grid = landscape if len(landscape.used) < len(portrait.used) else portrait

    stem = os.path.splitext(base_filename)[0]
    title = title or stem
    os.makedirs(output_dir, exist_ok=True)

    pages = grid.pages()
    cover = os.path.join(output_dir, f"{stem}_cover.svg")
    _render_cover(cover, shapes, grid, title, len(pages), test_square_mm, show_dashes)
    files = [cover]

    for n, (r, c) in enumerate(pages, start=2):
        label = grid.label(r, c)
        path = os.path.join(output_dir, f"{stem}_{label}.svg")
        header = f"{title}   {label}   page {n} of {len(pages) + 1}"
        _render_tile(path, shapes, grid, r, c, header, show_dashes, show_points, show_numbers)
        files.append(path)

    return files
