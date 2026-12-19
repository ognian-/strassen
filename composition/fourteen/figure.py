"""Render the rate figure from the numerical panel without external libraries."""

import json
from fractions import Fraction
from xml.etree import ElementTree as ET

from ..campaign14 import ARCHIVE


def render(panel):
    svg = ET.Element(
        "svg",
        xmlns="http://www.w3.org/2000/svg",
        viewBox="0 0 1160 488",
        width="1160",
        height="488",
        role="img",
    )

    def put(tag, **attrs):
        return ET.SubElement(svg, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})

    ET.SubElement(svg, "title").text = "Minimum logarithmic wire dimension in bits per copy"
    ET.SubElement(
        svg, "desc"
    ).text = "The unmarked fused rate reaches zero at 5/6 and the separate rate at 5/4. Among balanced splits with identical direction counts, the fused rate at half allowance varies with the full packet."
    ink = "#182e40"
    dark = "#40596c"
    light = "#dae3e8"
    sep = "#006a76"
    fused = "#b84a16"

    def label(x, y, s, size=16, align="start", color=dark, bold=False):
        put(
            "text",
            x=x,
            y=y,
            font_family="DejaVu Sans, sans-serif",
            font_size=size,
            font_weight=700 if bold else 400,
            text_anchor=align,
            fill=color,
        ).text = str(s)

    def line(x, y, r, z, c=light, w=1):
        put("line", x1=x, y1=y, x2=r, y2=z, stroke=c, stroke_width=w)

    def point(x, y, c, kind):
        if kind == 1:
            put("circle", cx=x, cy=y, r=5, fill=c)
        else:
            put("rect", x=x - 4.5, y=y - 4.5, width=9, height=9, fill=c)

    put("rect", width=1160, height=488, fill="white")
    label(32, 40, "Wire cost in bits per copy", 25, color=ink, bold=True)
    for x, s, c, j in ((850, "Separate", sep, 1), (1020, "Fused", fused, 3)):
        line(x - 18, 33, x + 18, 33, c, 3)
        point(x, 33, c, j)
        label(x + 28, 39, s, 17, color=c, bold=True)
    line(32, 62, 1128, 62)
    label(32, 97, "Unmarked grid", 19, color=ink, bold=True)
    label(665, 97, "Balanced splits at half allowance", 19, color=ink, bold=True)
    label(32, 121, "Asymptotic rates by scalar allowance", 15)
    label(665, 121, "Rows give packet counts at valuations 0, 1, 2", 15)
    line(636, 84, 636, 456)

    def X(a):
        return 65 + 420 * a

    def Y(b):
        return 405 - 48 * b

    for j in range(6):
        label(51, Y(j) + 5, j, 15, "end")
        line(X(0), Y(j), X(1.25), Y(j))
    for a, s in zip([0, 0.25, 0.5, 0.75, 1, 1.25], ["0", "¼", "½", "¾", "1", "5/4"]):
        label(X(a), 431, s, 16, "middle")
    label(330, 467, "Allowance per copy", 16, "middle", ink)
    data = [
        (float(Fraction(r[0])), r)
        for r in panel["full"]["curve"]
        if Fraction(r[0]) <= Fraction(5, 4)
    ]
    for j, c, stop in [(1, sep, 1.25), (3, fused, 5 / 6)]:
        xy = " ".join(f"{X(a):.2f},{Y(r[j]):.2f}" for a, r in data if a <= stop)
        put("polyline", points=xy, fill="none", stroke=c, stroke_width=3.5, stroke_linejoin="round")
        point(X(stop), 405, c, j)
    line(X(5 / 6), 351, X(5 / 6), 393, fused)
    label(X(5 / 6), 344, "5/6", 15, "middle", fused, True)
    y = Y(next(r[1] for a, r in data if a == 1))
    point(X(1), y, sep, 1)
    line(X(1), y - 9, X(1), y - 42, sep)
    label(X(1), y - 49, "0.2007", 15, "middle", sep, True)
    for col, name in ((1000, "Fused"), (1117, "Separate")):
        label(col, 160, name, 15, "end", fused if col == 1000 else sep, True)
    label(665, 160, "Packet", 15, color=ink, bold=True)
    for i, name in enumerate(("122", "130", "134", "136", "138")):
        y = 193 + 44 * i
        row = next(r for r in panel[name]["curve"] if r[0] == "1/2")
        label(665, y + 5, f"2, {name}, {214 - int(name)}", 15, color=ink)

        def x(j):
            return 768 + 130 * row[j]

        line(x(3), y, x(1), y, light, 4)
        for j, c, col in ((1, sep, 1117), (3, fused, 1000)):
            point(x(j), y, c, j)
            label(col, y + 5, f"{row[j]:.4f}", 16, "end", c)
    line(665, 405, 1120, 405)
    label(665, 434, "The last four splits share the same separate rate.", 15)
    label(665, 458, "Fusion distinguishes all five packet profiles.", 15)
    ET.indent(svg)
    return ET.tostring(svg, encoding="unicode")


if __name__ == "__main__":
    print(render(json.loads((ARCHIVE / "rates.json").read_text())))
