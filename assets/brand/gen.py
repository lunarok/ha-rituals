"""Write the Rituals icon SVGs (light and dark). GPL-3.0.

Looped arrow around a check mark; the arrow's colour moves through the day
(morning orange, sage, eucalyptus, evening indigo).

    python assets/brand/gen.py   # writes icon.svg and dark_icon.svg here

PNG files in custom_components/rituals/brand/ are these SVGs rendered at
256x256 (icon.png) and 512x512 (icon@2x.png), transparent background.
"""

import math
from pathlib import Path

C, R, W = 128, 88, 22
START, SWEEP = -50, 285  # degrees clockwise, 0 = right
SEGMENTS = 72


def _rgb(h):
    h = h.lstrip("#")
    return [int(h[i : i + 2], 16) for i in (0, 2, 4)]


def _color(stops, t):
    n = len(stops) - 1
    i = min(int(t * n), n - 1)
    u = t * n - i
    a, b = _rgb(stops[i]), _rgb(stops[i + 1])
    r, g, b2 = (round(x + (y - x) * u) for x, y in zip(a, b))
    return f"#{r:02x}{g:02x}{b2:02x}"


def _pt(deg, r=R):
    a = math.radians(deg)
    return C + r * math.cos(a), C + r * math.sin(a)


def svg(stops, check):
    parts = []
    end = START + SWEEP
    for i in range(SEGMENTS):
        a0 = START + SWEEP * i / SEGMENTS
        a1 = min(START + SWEEP * (i + 1) / SEGMENTS + 0.6, end)
        (x0, y0), (x1, y1) = _pt(a0), _pt(a1)
        cap = "round" if i == 0 else "butt"
        parts.append(
            f'<path d="M{x0:.2f},{y0:.2f} A{R},{R} 0 0 1 {x1:.2f},{y1:.2f}" '
            f'stroke="{_color(stops, i / (SEGMENTS - 1))}" stroke-width="{W}" '
            f'fill="none" stroke-linecap="{cap}"/>'
        )
    ex, ey = _pt(end)
    ta, na = math.radians(end + 90), math.radians(end)
    tip = (ex + 30 * math.cos(ta), ey + 30 * math.sin(ta))
    left = (ex + 27 * math.cos(na), ey + 27 * math.sin(na))
    right = (ex - 27 * math.cos(na), ey - 27 * math.sin(na))
    parts.append(
        f'<path d="M{left[0]:.1f},{left[1]:.1f} L{tip[0]:.1f},{tip[1]:.1f} '
        f'L{right[0]:.1f},{right[1]:.1f} Z" fill="{stops[-1]}" stroke="{stops[-1]}" '
        'stroke-width="6" stroke-linejoin="round"/>'
    )
    parts.append(
        f'<path d="M92,130 L117,155 L166,104" stroke="{check}" stroke-width="22" '
        'fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" '
        'width="256" height="256">\n  <!-- Rituals icon. GPL-3.0 -->\n  '
        + "\n  ".join(parts)
        + "\n</svg>\n"
    )


LIGHT = (["#F4A261", "#9CAF88", "#5E9C8F", "#6C6FB3"], "#6E8B5E")
DARK = (["#F6B07A", "#B5C7A2", "#7FBFB1", "#9A9DE0"], "#C9DDB8")

if __name__ == "__main__":
    here = Path(__file__).parent
    (here / "icon.svg").write_text(svg(*LIGHT))
    (here / "dark_icon.svg").write_text(svg(*DARK))
