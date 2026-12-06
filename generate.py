#!/usr/bin/env python3
"""Generate the v3 entry image for make.fun news-image-20261205.

Draws "The Global Daily", a one-page newspaper poster (1024x1024) that
sums up Saturday 5 December 2026 in six verified stories, from
stories.json. The only change over v2 is the chess story's label, which
now names the event: "FIDE World Championship, Geneva".

Usage:
    python3 generate.py [--stories stories.json] [--out entry.png]
    python3 generate.py --check-only   # validate the story file only

The render is fully deterministic: fixed layout constants, no clock,
no randomness, no network. Running it twice writes byte-identical PNGs.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# --- Canvas -----------------------------------------------------------------
WIDTH = 1024
HEIGHT = 1024
PAPER = (250, 247, 240)   # warm off-white newsprint
INK = (22, 21, 19)        # near-black ink
GREY = (90, 84, 76)       # source lines
RULE = (22, 21, 19)

MARGIN = 40
CONTENT_LEFT = MARGIN
CONTENT_RIGHT = WIDTH - MARGIN
CONTENT_WIDTH = CONTENT_RIGHT - CONTENT_LEFT
COLUMN_WIDTH = 456
GUTTER = 32
LEFT_X = CONTENT_LEFT
RIGHT_X = CONTENT_LEFT + COLUMN_WIDTH + GUTTER
COLUMN_RULE_X = CONTENT_LEFT + COLUMN_WIDTH + GUTTER // 2

# Rows: (top, height) for the three story rows.
ROW_1 = (176, 294)
ROW_2 = (490, 210)
ROW_3 = (720, 216)
FOOTER_RULE_Y = 946

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
SERIF = FONT_DIR / "DejaVuSerif.ttf"
SERIF_BOLD = FONT_DIR / "DejaVuSerif-Bold.ttf"
SANS_BOLD = FONT_DIR / "DejaVuSans-Bold.ttf"


def load_font(path, size):
    """Load a TrueType font; fail loudly if the file is missing."""
    if not Path(path).exists():
        raise SystemExit(f"missing font file: {path}")
    return ImageFont.truetype(str(path), size)


class Fonts:
    """All typefaces used by the poster, loaded once."""

    def __init__(self):
        self.masthead = load_font(SERIF_BOLD, 60)
        self.date_band = load_font(SERIF_BOLD, 24)
        self.kicker = load_font(SANS_BOLD, 15)
        self.kicker_small = load_font(SANS_BOLD, 14)
        self.headline_lead = load_font(SERIF_BOLD, 32)
        self.headline = load_font(SERIF_BOLD, 27)
        self.body_lead = load_font(SERIF, 18)
        self.body = load_font(SERIF, 17)
        self.source = load_font(SERIF, 13)
        self.footer = load_font(SERIF, 16)
        self.motif_letter = load_font(SANS_BOLD, 30)


def wrap_text(draw, text, font, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            trial = current + " " + word
            if draw.textlength(trial, font=font) <= max_width:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def draw_rule(draw, x0, y, x1, width=1):
    """A horizontal ink rule of the given thickness."""
    draw.line([(x0, y), (x1, y)], fill=RULE, width=width)


def draw_motif(draw, kind, x, y, size):
    """Draw a small vector motif for a story inside a size x size box."""
    cx = x + size // 2
    cy = y + size // 2
    if kind == "burst":
        # Sarov: an explosion burst - twelve rays from a centre.
        for i in range(12):
            angle = i * 30.0
            import math
            rad = math.radians(angle)
            x1 = cx + int(10 * math.cos(rad))
            y1 = cy + int(10 * math.sin(rad))
            x2 = cx + int((size // 2) * math.cos(rad))
            y2 = cy + int((size // 2) * math.sin(rad))
            draw.line([(x1, y1), (x2, y2)], fill=INK, width=3)
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=INK)
    elif kind == "skyline":
        # Kyiv: a city skyline of four blocks.
        widths = [12, 16, 10, 14]
        heights = [30, 44, 24, 38]
        bx = x + 2
        for w, h in zip(widths, heights):
            draw.rectangle([bx, y + size - h, bx + w, y + size], fill=INK)
            bx += w + 2
    elif kind == "arrow":
        # RBI: a rising arrow over a baseline.
        draw.line([(x + 4, y + size - 8), (x + size - 4, y + size - 8)],
                  fill=INK, width=3)
        draw.line([(x + 8, y + size - 12), (x + size // 2, y + 14),
                   (x + size - 8, y + 20)], fill=INK, width=3)
        draw.line([(x + size - 8, y + 20), (x + size - 18, y + 18)],
                  fill=INK, width=3)
        draw.line([(x + size - 8, y + 20), (x + size - 10, y + 30)],
                  fill=INK, width=3)
    elif kind == "coin":
        # Bitcoin: a coin with a B.
        draw.ellipse([x + 2, y + 2, x + size - 2, y + size - 2],
                     outline=INK, width=3)
        letter = "B"
        font = load_font(SANS_BOLD, 30)
        draw.text((cx, cy), letter, font=font, fill=INK, anchor="mm")
    elif kind == "pin":
        # Beirut: a map pin.
        draw.ellipse([cx - 12, y + 4, cx + 12, y + 28], outline=INK, width=3)
        draw.polygon([(cx - 10, y + 22), (cx + 10, y + 22), (cx, y + size - 4)],
                     fill=INK)
        draw.ellipse([cx - 4, y + 12, cx + 4, y + 20], fill=INK)
    elif kind == "board":
        # Chess: a four-by-four checkerboard.
        cell = size // 4
        for row in range(4):
            for col in range(4):
                if (row + col) % 2 == 0:
                    draw.rectangle(
                        [x + col * cell, y + row * cell,
                         x + (col + 1) * cell, y + (row + 1) * cell],
                        fill=INK)
    else:
        # Unknown motif: draw nothing rather than fail the render.
        pass


def draw_story(draw, story, box, fonts):
    """Render one story into its box; returns the y just below the story."""
    x, y, width = box
    lead = bool(story.get("lead"))
    headline_font = fonts.headline_lead if lead else fonts.headline
    headline_step = 40 if lead else 33
    body_font = fonts.body_lead if lead else fonts.body
    body_step = 24 if lead else 23
    kicker_font = fonts.kicker if lead else fonts.kicker_small

    motif_size = 56
    text_width = width - motif_size - 8

    # Kicker (section label) on the left, motif top-right.
    draw.text((x, y), story["kicker"], font=kicker_font, fill=INK)
    draw_motif(draw, story.get("motif", ""), x + width - motif_size, y,
               motif_size)
    cursor = y + 22

    # Headline, wrapped to leave room for the motif on its first lines.
    for line in wrap_text(draw, story["headline"], headline_font, text_width):
        draw.text((x, cursor), line, font=headline_font, fill=INK)
        cursor += headline_step
    cursor += 4

    # Body copy, full cell width.
    for line in wrap_text(draw, story["body"], body_font, width):
        draw.text((x, cursor), line, font=body_font, fill=INK)
        cursor += body_step

    # Source line.
    cursor += 6
    draw.text((x, cursor), story["source"], font=fonts.source, fill=GREY)
    cursor += 20
    return cursor


def validate(data):
    """Check the story file before drawing anything."""
    if data.get("masthead") != "THE GLOBAL DAILY":
        raise SystemExit("masthead must be THE GLOBAL DAILY")
    if data.get("date_band") != "SATURDAY, 5 DECEMBER 2026":
        raise SystemExit("date band must be SATURDAY, 5 DECEMBER 2026")
    if not data.get("footer"):
        raise SystemExit("footer text is required")
    stories = data.get("stories")
    if not isinstance(stories, list) or len(stories) != 6:
        raise SystemExit("stories.json must hold exactly 6 stories")
    chess = [s for s in stories if s.get("id") == "chess"]
    if len(chess) != 1:
        raise SystemExit("exactly one chess story is required")
    if "fide world championship, geneva" not in chess[0].get("kicker", "").lower():
        raise SystemExit("chess label must name FIDE World Championship, Geneva")
    for story in stories:
        for field in ("id", "kicker", "headline", "body", "source"):
            if not story.get(field):
                raise SystemExit(f"story {story.get('id')} lacks {field}")
        if len(story["body"].split()) > 60:
            raise SystemExit(f"story {story['id']} body is over 60 words")
    return True


def build_image(data):
    """Compose the full 1024x1024 newspaper poster."""
    fonts = Fonts()
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)

    # Masthead.
    draw_rule(draw, CONTENT_LEFT, 24, CONTENT_RIGHT, 2)
    draw.text((WIDTH // 2, 30), data["masthead"], font=fonts.masthead,
              fill=INK, anchor="ma")
    draw_rule(draw, CONTENT_LEFT, 106, CONTENT_RIGHT, 3)
    draw_rule(draw, CONTENT_LEFT, 112, CONTENT_RIGHT, 1)

    # Date band: black bar, white caps.
    draw.rectangle([CONTENT_LEFT, 120, CONTENT_RIGHT, 160], fill=INK)
    draw.text((WIDTH // 2, 140), data["date_band"], font=fonts.date_band,
              fill=PAPER, anchor="mm")

    # Column rule between the two columns.
    draw.line([(COLUMN_RULE_X, ROW_1[0]), (COLUMN_RULE_X, ROW_3[0] + ROW_3[1])],
              fill=RULE, width=1)

    stories = data["stories"]
    boxes = [
        (LEFT_X, ROW_1[0], COLUMN_WIDTH),
        (RIGHT_X, ROW_1[0], COLUMN_WIDTH),
        (LEFT_X, ROW_2[0], COLUMN_WIDTH),
        (RIGHT_X, ROW_2[0], COLUMN_WIDTH),
        (LEFT_X, ROW_3[0], COLUMN_WIDTH),
        (RIGHT_X, ROW_3[0], COLUMN_WIDTH),
    ]
    for story, box in zip(stories, boxes):
        draw_story(draw, story, box, fonts)

    # Row rules.
    draw_rule(draw, CONTENT_LEFT, ROW_1[0] + ROW_1[1] + 8, CONTENT_RIGHT, 1)
    draw_rule(draw, CONTENT_LEFT, ROW_2[0] + ROW_2[1] + 8, CONTENT_RIGHT, 1)

    # Footer.
    draw_rule(draw, CONTENT_LEFT, FOOTER_RULE_Y, CONTENT_RIGHT, 1)
    draw.text((WIDTH // 2, FOOTER_RULE_Y + 12), data["footer"],
              font=fonts.footer, fill=INK, anchor="ma")
    return image


def main(argv=None):
    """Entry point: validate, render, save, and report the file hash."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stories", default=None,
                        help="stories.json path (default: beside generate.py)")
    parser.add_argument("--out", default="entry.png",
                        help="output PNG path (default: entry.png)")
    parser.add_argument("--check-only", action="store_true",
                        help="validate the story file and exit")
    args = parser.parse_args(argv)

    here = Path(__file__).resolve().parent
    stories_path = Path(args.stories) if args.stories else here / "stories.json"
    with open(stories_path, encoding="utf-8") as handle:
        data = json.load(handle)
    validate(data)
    if args.check_only:
        print("stories.json OK: 6 stories, chess label names the event")
        return 0

    image = build_image(data)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(out_path, format="PNG")
    raw = out_path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    print(f"wrote {out_path} ({len(raw)} bytes, sha256 {digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
