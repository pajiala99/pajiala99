"""Draw the three contact badges under the profile header (Portfolio, LinkedIn, Email).

They copy the look of shields.io's for-the-badge style, which forces all text to capitals and so showed
the email as HARDIKPAJIALA@GMAIL.COM. Here the labels stay in capitals and the values keep their real case.
Run locally on a Mac when a contact detail changes (it measures text with the system's Verdana):
    python3 scripts/build_badges.py
The daily workflow doesn't run this; the badges are static. Bump ?v=N on the README links after a change.
Logos: Simple Icons (Gmail) and Font Awesome (LinkedIn), as packaged by react-icons; the globe is drawn here.
"""
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import ImageFont

OUT = Path(__file__).resolve().parent.parent / "assets"
VERDANA = "/System/Library/Fonts/Supplemental/Verdana.ttf"
VERDANA_BOLD = "/System/Library/Fonts/Supplemental/Verdana Bold.ttf"
H, SIZE, LOGO = 28, 10, 14          # shields for-the-badge: 28 px tall, 10 px text, 14 px logo
LABEL_BG = "#555"
LABEL_TRACK, VALUE_TRACK = 1.25, 0.6  # extra px between letters

LOGOS = {
    "globe": {
        "viewBox": "0 0 24 24",
        "stroke": True,   # drawn here: the GitHub Pages logo is a wordmark, unreadable at 14 px
        "paths": [
            "M12 2a10 10 0 1 0 0 20a10 10 0 1 0 0-20z",
            "M2 12h20M12 2c3.2 2.9 4.6 6.4 4.6 10S15.2 19.1 12 22c-3.2-2.9-4.6-6.4-4.6-10S8.8 4.9 12 2z"
        ]
    },
    "linkedin": {
        "viewBox": "0 0 448 512",
        "paths": [
            "M416 32H31.9C14.3 32 0 46.5 0 64.3v383.4C0 465.5 14.3 480 31.9 480H416c17.6 0 32-14.5 32-32.3V64.3c0-17.8-14.4-32.3-32-32.3zM135.4 416H69V202.2h66.5V416zm-33.2-243c-21.3 0-38.5-17.3-38.5-38.5S80.9 96 102.2 96c21.2 0 38.5 17.3 38.5 38.5 0 21.3-17.2 38.5-38.5 38.5zm282.1 243h-66.4V312c0-24.8-.5-56.7-34.5-56.7-34.6 0-39.9 27-39.9 54.9V416h-66.4V202.2h63.7v29.2h.9c8.9-16.8 30.6-34.5 62.9-34.5 67.2 0 79.7 44.3 79.7 101.9V416z"
        ]
    },
    "gmail": {
        "viewBox": "0 0 24 24",
        "paths": [
            "M24 5.457v13.909c0 .904-.732 1.636-1.636 1.636h-3.819V11.73L12 16.64l-6.545-4.91v9.273H1.636A1.636 1.636 0 0 1 0 19.366V5.457c0-2.023 2.309-3.178 3.927-1.964L5.455 4.64 12 9.548l6.545-4.91 1.528-1.145C21.69 2.28 24 3.434 24 5.457z"
        ]
    }
}

BADGES = [
    ("portfolio", "PORTFOLIO", "pajiala99.github.io", "#d4a94c", "globe", "#16130a"),   # dark text: white on this gold is 2.2:1
    ("linkedin", "LINKEDIN", "hardik-pajiala", "#0A66C2", "linkedin", "#fff"),
    ("email", "EMAIL", "hardikpajiala@gmail.com", "#555", "gmail", "#fff"),
]


def width(text, path, track):
    """Rendered width in px at SIZE, with the tracking the badge adds between letters."""
    font = ImageFont.truetype(path, SIZE * 20)
    return font.getlength(text) / 20 + track * (len(text) - 1)


def badge(label, value, color, logo, ink):
    lw_text, vw_text = width(label, VERDANA, LABEL_TRACK), width(value, VERDANA_BOLD, VALUE_TRACK)
    label_w = round(9 + LOGO + 6 + lw_text + 12)
    value_w = round(12 + vw_text + 12)
    w = label_w + value_w
    icon = LOGOS[logo]
    paths = "".join(f'<path d="{d}"/>' for d in icon["paths"])
    paint = 'fill="none" stroke="#fff" stroke-width="2"' if icon.get("stroke") else 'fill="#fff"'
    title = escape(f"{label.title()}: {value}")
    # textLength pins each text to its measured width, so a viewer without Verdana still fits the box
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{H}" role="img" aria-label="{title}">'
        f"<title>{title}</title>"
        f'<g shape-rendering="crispEdges"><rect width="{label_w}" height="{H}" fill="{LABEL_BG}"/>'
        f'<rect x="{label_w}" width="{value_w}" height="{H}" fill="{color}"/></g>'
        f'<svg x="9" y="{(H - LOGO) / 2}" width="{LOGO}" height="{LOGO}" viewBox="{icon["viewBox"]}" {paint}>{paths}</svg>'
        f'<g fill="#fff" font-family="Verdana,Geneva,DejaVu Sans,sans-serif" font-size="{SIZE}" text-rendering="geometricPrecision">'
        f'<text x="{9 + LOGO + 6}" y="17.5" textLength="{lw_text:.1f}">{escape(label)}</text>'
        f'<text x="{label_w + 12}" y="17.5" textLength="{vw_text:.1f}" font-weight="bold" fill="{ink}">{escape(value)}</text>'
        "</g></svg>\n"
    )


def main():
    for name, label, value, color, logo, ink in BADGES:
        svg = badge(label, value, color, logo, ink)
        (OUT / f"badge-{name}.svg").write_text(svg)
        print(f"  badge-{name}.svg")


if __name__ == "__main__":
    main()
