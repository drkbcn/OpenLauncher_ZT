#!/usr/bin/env python3
"""Heated-grip and heated-seat icons of the 2026 Zontes 368G as skin `path` elements.

The outlines are the ones the Launcher itself draws in the MCU quick bar (heat_icons.h), so a skin shows the same
icons as the bar. Each icon is three paths (1, 2 and 3 arrows); only the one for the current level is visible,
nothing at level 0.

  python3 tools/skin_heat_icons.py <x> <y> <size> [pitch]            three icons in a row
  python3 tools/skin_heat_icons.py <x1> <y1> <x2> <y2> <x3> <y3> <size>   each icon where you want it

x, y = centre of an icon (grips, rider seat, passenger seat), size = icon width in pixels, white. Prints one `group`
element to paste into skin.json elements. Skin fields used: grip_heat, has_seat_heat, seat_heat, seat_r_heat.
"""
import json
import sys

SEAT_START = (-42.6, -1.4)
SEAT_BUMP = [-26.6, -1.3, -28.0, -7.0, -28.9, -7.3, -29.0, -13.9, -29.9, -15.1, -31.1, -15.4,
             -31.9, -17.7, -28.8, -25.1, -27.5, -26.5, -26.6, -26.4, -25.0, -22.2, -24.2, -21.6,
             -24.0, -19.7, -22.9, -18.4, -23.6, -15.4, -24.9, -14.9, -25.0, -13.7, -23.9, -8.3,
             -20.5, -1.9, -21.7, -1.1, -21.7, 0.3, -21.1, 0.8, -24.4, 1.1, -25.4, 8.6,
             -26.7, 12.0, -27.6, 12.5, -28.3, 15.2, -23.7, 14.5, -20.0, 4.6, -19.8, -0.7,
             -16.4, -1.2]
SEAT_REST = [9.1, -1.6, 14.2, -9.1, 20.2, -21.4, 21.7, -22.8, 34.5, -23.2, 36.1, -23.0,
             36.3, -22.1, 37.2, -21.8, 36.5, -17.9, 34.1, -12.8, 31.9, -9.9, 22.9, 8.9,
             14.3, 23.7, 13.0, 23.8, 12.8, 25.0, -14.4, 24.9, -33.9, 24.6, -36.0, 23.2,
             -37.9, 20.8, -40.4, 16.1, -42.8, 10.3, -44.5, 5.9, -45.0, 1.8, -44.4, -0.3]
SEAT_F = [28.2, 6.7, 43.5, 6.4, 43.6, 10.0, 31.7, 10.2, 31.8, 14.3, 42.8, 14.1,
          42.9, 17.7, 31.9, 17.9, 32.0, 26.4, 28.6, 26.5]
SEAT_R = [28.4, 6.7, 44.8, 6.4, 45.0, 16.5, 31.5, 16.8, 31.7, 26.5, 28.8, 26.6]
SEAT_R_HOLE = [31.4, 10.1, 42.0, 9.9, 42.0, 13.1, 31.4, 13.3]
SEAT_R_LEG = [42.2, 18.4, 45.0, 18.3, 45.2, 26.2, 42.3, 26.3]
SEAT_PITCH = 10.2

GRIP_BUMP = [-12.1, -6.8, -11.9, -10.2, -13.1, -19.4, -15.2, -21.4, -15.3, -23.7, -12.7, -29.0, -11.9, -32.8, -10.1, -33.2,
             -8.5, -30.2, -8.1, -28.1, -7.2, -27.5, -6.9, -25.2, -6.0, -24.4, -6.1, -21.9, -7.9, -21.0, -8.6, -19.5,
             -8.4, -15.6, -7.6, -14.5, -7.0, -10.6, -5.1, -8.3, -4.9, -6.7, -5.1, -5.9, -8.5, -5.4, -8.4, -4.2,
             -7.5, -3.4, -7.4, 0.1, -9.0, 4.7, -11.3, 8.7, -11.2, 10.0, -7.4, 10.0, -5.8, 8.0, -2.8, 0.6, -3.3, -6.0, -1.6, -7.0]
GRIP_REST = [36.6, -6.9, 37.7, -7.1, 39.7, -9.5, 43.0, -9.6, 44.8, -8.2, 45.0, -4.2, 44.4, 22.6, 43.1, 25.1,
             41.2, 26.6, 39.3, 26.7, 36.6, 23.5, 34.1, 22.5, 10.6, 23.1, -32.5, 22.4, -34.0, 23.9, -34.9, 29.3,
             -37.0, 33.1, -45.0, 33.2, -45.0, -15.5, -44.6, -16.3, -36.4, -16.2, -35.6, -15.2]
GRIP_DX = [-1.9, 10.2, 21.7]


def poly(pts, cx, cy, s):
    xy = [(cx + pts[i] * s, cy + pts[i + 1] * s) for i in range(0, len(pts), 2)]
    return "M" + " L".join("%.1f %.1f" % p for p in xy) + " Z"


def grips_d(level, cx, cy, s):
    pts = [-34.0, -6.9]
    for k in range(level):
        pts += [GRIP_BUMP[i] + (GRIP_DX[k] if i % 2 == 0 else 0) for i in range(len(GRIP_BUMP))]
    pts += GRIP_REST
    return poly(pts, cx, cy, s)


def seat_d(level, rear, cx, cy, s):
    body = list(SEAT_START)
    for k in range(level):
        body += [SEAT_BUMP[i] + (k * SEAT_PITCH if i % 2 == 0 else 0) for i in range(len(SEAT_BUMP))]
    body += SEAT_REST
    letter = poly(SEAT_R, cx, cy, s) + " " + poly(SEAT_R_HOLE, cx, cy, s) + " " + poly(SEAT_R_LEG, cx, cy, s) if rear \
        else poly(SEAT_F, cx, cy, s)
    return [poly(body, cx, cy, s), letter]


def group(grips, seat_f, seat_r, size, colour="#ffffff"):
    """grips, seat_f, seat_r = (x, y) centres; size = icon width."""
    s = size / 100.0
    els = []
    for level in (1, 2, 3):
        els.append({"type": "path", "d": grips_d(level, grips[0], grips[1], s), "fill": colour,
                    "visible": "grip_heat == %d" % level})
    for level in (1, 2, 3):
        els.append({"type": "path", "d": seat_d(level, False, seat_f[0], seat_f[1], s), "fill": colour,
                    "visible": "has_seat_heat && seat_heat == %d" % level})
    for level in (1, 2, 3):
        els.append({"type": "path", "d": seat_d(level, True, seat_r[0], seat_r[1], s), "fill": colour,
                    "visible": "seat_r_heat == %d" % level})
    return {"type": "group", "id": "heat", "elements": els}


def row(x, y, size, colour="#ffffff", pitch=1.2):
    """The three icons side by side, first centre at (x, y)."""
    return group((x, y), (x + size * pitch, y), (x + 2 * size * pitch, y), size, colour)


if __name__ == "__main__":
    a = [v for v in sys.argv[1:] if not v.startswith("--")]
    if len(a) == 7:  # x1 y1 x2 y2 x3 y3 size
        v = [float(t) for t in a]
        print(json.dumps(group((v[0], v[1]), (v[2], v[3]), (v[4], v[5]), v[6]), indent=1))
    elif len(a) >= 3:  # x y size [pitch]
        print(json.dumps(row(float(a[0]), float(a[1]), float(a[2]), pitch=float(a[3]) if len(a) > 3 else 1.2), indent=1))
    else:
        sys.exit(__doc__)
