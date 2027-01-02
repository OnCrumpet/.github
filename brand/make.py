#!/usr/bin/env python3
"""Draw Crumpet's organisation pictures from the Crumpet Brand Guidelines (v0.1).

    python3 brand/make.py

The Ring C and wordmark, the app icons (a white object coming out of a portal on the
app's flavour, passing under the portal's left edge and over its right, about 7% of
its ink hidden), the profile banner and each repository's social preview. The
objects are the icon sheet's drawings. Needs rsvg-convert, ImageMagick (`magick`)
and the Rubik typeface installed (Google Fonts, Open Font License).
"""

import math
import os
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
W = "#ffffff"
APRICOT, CHARCOAL, CREAM, SOFT = "#ffa66b", "#2d2d2d", "#ffe3c8", "#fff3ea"
RING_C = "M59.22 22A29 29 0 1 0 59.22 42L39.5 42A12.5 12.5 0 1 1 39.5 22Z"
CX, CY, R, SAFE, MOST_HIGH, HIDDEN = 32.0, 32.0, 20.0, 8.0, 48.0, 0.07

# Each app: its flavour (tile, portal, deep) and its object, drawn on a 64-unit square
# with `d` as the colour of the details cut into it.
def cart(d):
    return (
        f'<rect x="22" y="11" width="12" height="12" rx="3.5" fill="{W}"/>'
        f'<rect x="37" y="9" width="12" height="14" rx="3.5" fill="{W}" transform="rotate(12 43 16)"/>'
        f'<path d="M2 17h7.5l4 8" fill="none" stroke="{W}" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="M13 25H57Q61 25 60 29L56 44Q55 48 51 48H20Q16 48 15 44Z" fill="{W}" stroke="{W}" stroke-width="2" stroke-linejoin="round"/>'
        f'<circle cx="23" cy="56" r="4.4" fill="{W}"/><circle cx="48" cy="56" r="4.4" fill="{W}"/>'
        f'<path d="M21 34H55" stroke="{d}" stroke-width="2.4" stroke-linecap="round"/>'
    )


def truck(d):
    windows = "".join(
        f'<rect x="{x}" y="{y}" width="4" height="4" rx="1" fill="{W}"/>'
        for x, y in [(14.5, 23.5), (19.5, 23.5), (14.5, 28.5), (19.5, 28.5)]
    )
    return (
        f'<rect x="0" y="12" width="38" height="32" rx="5" fill="{W}"/>'
        f'<path d="M41 22H52L60 32V44H41Z" fill="{W}" stroke="{W}" stroke-width="3" stroke-linejoin="round"/>'
        f'<path d="M45 26H51L56 32H45Z" fill="{d}"/><rect x="10" y="19" width="18" height="18" rx="5.4" fill="{d}"/>'
        f"{windows}"
        f'<circle cx="13" cy="48" r="7" fill="{W}" stroke="{d}" stroke-width="2.5"/>'
        f'<circle cx="49" cy="48" r="7" fill="{W}" stroke="{d}" stroke-width="2.5"/>'
    )


def longboard(d):
    board = "M2 28C2 24.5 5 22 10 21.5C26 20 44 20.5 52 22.5C59 24.5 63 28 63 32C63 36 59 39.5 52 41.5C44 43.5 26 44 10 42.5C5 42 2 39.5 2 36Z"
    return (
        f'<g transform="rotate(-8 32 32)"><path d="{board}" fill="{W}"/>'
        f'<path d="M9 32H55" fill="none" stroke="{d}" stroke-width="2.8" stroke-linecap="round"/></g>'
    )


APPS = {
    "store": ("Crumpet Market", ("#4571c6", "#30539a", "#243e74"), cart),
    "fetch": ("Crumpet Fetch", ("#5d6b7c", "#475463", "#343e4a"), truck),
    "browser": ("Crumpet Browser", ("#09848f", "#066870", "#054e54"), longboard),
}


def run(*args, **kw):
    return subprocess.run(args, check=True, capture_output=True, **kw).stdout


def render(svg, path, width, height=None):
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as f:
        f.write(svg)
    run("rsvg-convert", "-w", str(width), "-h", str(height or width), f.name, "-o", path)
    os.unlink(f.name)


def ink_box(obj):
    """The object's outline as drawn, in units, with the sheet's 1.5 around it."""
    size, span = 1280, 128.0  # units -32..96, 10 px a unit
    with tempfile.TemporaryDirectory() as work:
        png = os.path.join(work, "o.png")
        render(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-32 -32 {span} {span}">{obj("#000")}</svg>', png, size)
        w, h, x, y = map(int, run("magick", png, "-trim", "-format", "%w %h %X %Y", "info:").decode().replace("+", "").split())
    u = span / size
    return (x * u - 32 - 1.5, (x + w) * u - 32 + 1.5, y * u - 32 - 1.5, (y + h) * u - 32 + 1.5)


def placed(box, inner):
    x0, x1, y0, y1 = box
    left = CX - R - inner
    k = min((64 - SAFE - left) / (x1 - x0), MOST_HIGH / (y1 - y0))
    return k, left - k * x0, CY - k * (y0 + y1) / 2


def hidden_share(obj, box, inner, size=128):
    k, tx, ty = placed(box, inner)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><g transform="translate({tx:.3f} {ty:.3f}) scale({k:.4f})">{obj("#000")}</g></svg>'
    with tempfile.TemporaryDirectory() as work:
        png = os.path.join(work, "o.png")
        render(svg.replace(W, "#000000"), png, size)
        alpha = run("magick", png, "-alpha", "extract", "-depth", "8", "gray:-")
    total = hidden = 0.0
    for i, a in enumerate(alpha):
        if a:
            x, y = ((i % size) + 0.5) * 64 / size, ((i // size) + 0.5) * 64 / size
            total += a
            if x < CX and math.hypot(x - CX, y - CY) > R - 0.2:  # a hair inside the edge, so what only touches it does not count
                hidden += a
    return hidden / total


def solve(obj, box):
    lo, hi = -8.0, 16.0
    for _ in range(10):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if hidden_share(obj, box, mid) < HIDDEN else (lo, mid)
    return hi


def left_cover(tile):
    box, radius = [], 14
    for x, y, start in [(64 - radius, radius, -90), (64 - radius, 64 - radius, 0), (radius, 64 - radius, 90), (radius, radius, 180)]:
        for i in range(9):
            a = math.radians(start + i * 90 / 8)
            box.append((x + radius * math.cos(a), y + radius * math.sin(a)))
    half = []
    for i, a in enumerate(box):
        b = box[(i + 1) % len(box)]
        sa, sb = a[0] - CX, b[0] - CX
        if sa <= 0:
            half.append(a)
        if (sa < 0 < sb) or (sb < 0 < sa):
            t = sa / (sa - sb)
            half.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    r = R  # the portal's own radius: any smaller and its left half is too, with a step on the centre line
    points = "L".join(f"{x:.2f} {y:.2f}" for x, y in half)
    return f'<path fill-rule="evenodd" d="M{points}ZM{CX} {CY + r}A{r} {r} 0 0 1 {CX} {CY - r}Z" fill="{tile}"/>'


def icon_body(app, rounded=True):
    """The icon's insides on a 64-unit square (no <svg>), and the clip id it uses."""
    _, (tile, portal, deep), obj = APPS[app]
    box = ink_box(obj)
    k, tx, ty = placed(box, solve(obj, box))
    corner = f' rx="{64 * 0.22:.2f}"' if rounded else ""
    clip = f"tile-{app}"
    return (
        f'<defs><clipPath id="{clip}"><rect width="64" height="64"{corner}/></clipPath></defs>'
        f'<g clip-path="url(#{clip})"><rect width="64" height="64" fill="{tile}"/>'
        f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="{deep}"/>'
        f'<circle cx="{CX + 2.4}" cy="{CY + 1.8}" r="{R - 2.9}" fill="{portal}"/>'
        f'<g transform="translate({tx:.3f} {ty:.3f}) scale({k:.4f})">{obj(portal)}</g>'
        f"{left_cover(tile)}</g>"
    )


def svg64(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">{body}</svg>'


def text(x, y, size, words, fill=CHARCOAL, weight=700, spacing=-0.03, anchor="start"):
    return (
        f'<text x="{x}" y="{y}" font-family="Rubik" font-weight="{weight}" font-size="{size}" '
        f'letter-spacing="{spacing * size:.2f}" fill="{fill}" text-anchor="{anchor}">{words}</text>'
    )


def lockup(x, y_mid, mark):
    """The Ring C and the wordmark: mark about 1.25 times the type, a fifth of its height apart."""
    size = mark / 1.25
    return (
        f'<g transform="translate({x} {y_mid - mark / 2}) scale({mark / 64})"><path d="{RING_C}" fill="{APRICOT}"/></g>'
        + text(x + mark * 1.2, y_mid + size * 0.36, size, "crumpet")
    )


def placed_icon(app, x, y, size, bodies):
    return f'<g transform="translate({x} {y}) scale({size / 64})">{bodies[app]}</g>'


def banner(bodies):
    """The profile README's header: the lockup, what Crumpet is, and its apps."""
    apps = [("store", "Market"), ("fetch", "Fetch"), ("browser", "Browser")]
    tiles = "".join(
        placed_icon(app, 812 + i * 150, 128, 112, bodies) + text(868 + i * 150, 276, 22, name, weight=500, spacing=0, anchor="middle")
        for i, (app, name) in enumerate(apps)
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 400">'
        f'<rect width="1280" height="400" rx="28" fill="{SOFT}"/>'
        + lockup(72, 168, 104)
        + text(76, 262, 30, "Every app. Every game.", weight=500, spacing=0)
        + text(76, 302, 30, "Every screen.", weight=500, spacing=0)
        + tiles
        + "</svg>"
    )


def social(app, title, line, bodies):
    """A repository's social preview (1280 x 640): its app's icon, its name, one line."""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 640">'
        f'<rect width="1280" height="640" fill="{SOFT}"/>'
        + placed_icon(app, 96, 150, 220, bodies)
        + text(372, 262, 76, title, spacing=-0.02)
        + "".join(text(376, 330 + i * 46, 32, part, weight=400, spacing=0) for i, part in enumerate(line))
        + lockup(96, 540, 56)
        + "</svg>"
    )


def family(bodies):
    """The family's own social preview (1280 x 640): the banner on a full ground."""
    inner = banner(bodies).replace("<svg ", '<svg y="120" width="1280" height="400" ', 1)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 640">'
        f'<rect width="1280" height="640" fill="{SOFT}"/>{inner}</svg>'
    )


def avatar():
    """The organisation's picture: the Ring C alone, with clear space of the ring's
    thickness (16.5 units) on every side."""
    pad = 16.5
    side = 58 + 2 * pad
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{3 - pad} {3 - pad} {side} {side}">'
        f'<rect x="{3 - pad}" y="{3 - pad}" width="{side}" height="{side}" fill="{W}"/>'
        f'<path d="{RING_C}" fill="{APRICOT}"/></svg>'
    )


REPOS = {
    "Crumpet-Market": ("store", "Crumpet Market", ["Every app. Every screen.", "Only what runs on your device."]),
    "Crumpet-Market-Language-Packs": ("store", "Language packs", ["Crumpet Market's translations", "of reviews, on the device."]),
    "Crumpet-Fetch": ("fetch", "Crumpet Fetch", ["Finds software for your device", "and installs it. Build on it."]),
    "Crumpet-Fetch-Recipes": ("fetch", "Fetch recipes", ["How to get an app from its", "maker's own website."]),
    "Crumpet-Fetch-Run-Recipes": ("fetch", "Run recipes", ["What a Windows program needs", "to run on Linux."]),
    "Crumpet-Browser": ("browser", "Crumpet Browser", ["A web browser for the TV,", "driven by a remote."]),
    "Crumpet-Browser-Web": ("browser", "Crumpet Browser", ["On the web: what it is,", "and where to get it."]),
    "Crumpet-Browser-Profiles": ("browser", "Browser profiles", ["Small settings that make", "one website work on a TV."]),
}


def main():
    out = lambda *p: os.path.join(HERE, *p)
    os.makedirs(out("icons"), exist_ok=True)
    os.makedirs(out("social"), exist_ok=True)
    with open(out("crumpet-mark.svg"), "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><path d="{RING_C}" fill="{APRICOT}"/></svg>\n')
    render(avatar(), out("avatar.png"), 1024)
    render(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 140">' + lockup(10, 70, 104) + "</svg>",
        out("crumpet-lockup.png"),
        1040,
        280,
    )
    bodies = {}
    for app in APPS:
        bodies[app] = icon_body(app)
        with open(out("icons", f"{app}.svg"), "w") as f:
            f.write(svg64(icon_body(app, rounded=False)) + "\n")
        render(svg64(bodies[app]), out("icons", f"{app}.png"), 512)
        print("icon", app)
    render(banner(bodies), out("banner.png"), 2560, 800)
    render(family(bodies), out("social", "Crumpet.png"), 1280, 640)
    for repo, (app, title, line) in REPOS.items():
        render(social(app, title, line, bodies), out("social", f"{repo}.png"), 1280, 640)
    print("done")


if __name__ == "__main__":
    main()
