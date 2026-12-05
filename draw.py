#!/usr/bin/env python3
"""Draw "The World in One Day - 5 December 2026" as a newspaper front page.

Pure Python stdlib + Pillow. Running this file regenerates front-page.png
(1024x1024) in the current directory, deterministically.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 48
CONTENT_W = W - 2 * MARGIN
PAPER = (247, 243, 232)
INK = (24, 22, 18)
FAINT = (110, 102, 88)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Split text into lines that fit max_w, word by word."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, fnt, lh, fill=INK):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def centered(draw, cx, y, text, fnt, fill=INK):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


def rule(draw, y, thick=1, x0=MARGIN, x1=W - MARGIN):
    draw.rectangle([x0, y, x1, y + thick - 1], fill=INK)


# ---------------------------------------------------------------- stories

LEAD_HEAD = "US F-16 Goes Down Near Strait of Hormuz; Pilot Rescued"
LEAD_BODY = (
    "A US F-16 fighter jet crashed near the Strait of Hormuz on Friday; "
    "the pilot ejected safely and was recovered, with a drone boat aiding "
    "the rescue."
)

ROW1 = [
    (
        "EU Moves to Curb Scrap and Critical-Mineral Exports",
        "The European Commission will propose export restrictions on scrap "
        "metal and waste containing critical raw materials, in a bid to "
        "reduce dependence on China.",
    ),
    (
        "Lagarde to Leave ECB and Chair the Davos Forum",
        "The World Economic Forum's board voted to offer ECB president "
        "Christine Lagarde its chair position, and she has said she "
        "intends to accept.",
    ),
    (
        "Papua Unrest Kills 62 in Indonesia",
        "Riots over Papua self-rule have killed 62 people in Indonesia.",
    ),
]

ROW2 = [
    (
        "Blast at Russian Nuclear Centre Kills Five",
        "Five people died in a munitions blast at a Russian nuclear "
        "centre, authorities said.",
    ),
    (
        "Rome's 2,000-Year-Old Marvel Reopens to the Public",
        "A 2,000-year-old engineering marvel from ancient Rome has opened "
        "to the public after a major restoration.",
    ),
]

BRIEFS = [
    "Former US national security adviser John Bolton sentenced to six "
    "months in federal prison",
    "Judge allows Trump administration to close the Kennedy Center for "
    "two years of renovations",
    "India's RBI raises repo rate by 50 basis points to 6%",
]


# ---------------------------------------------------------------- drawing

def masthead(draw):
    rule(draw, 34, thick=1)
    centered(draw, W / 2, 46, "The World in One Day",
             font(SERIF_BOLD, 64))
    f_date = font(SERIF, 17)
    draw.text((MARGIN, 132), "Saturday, 5 December 2026",
              font=f_date, fill=INK)
    right = "One image - the day's world news"
    rw = draw.textlength(right, font=f_date)
    draw.text((W - MARGIN - rw, 132), right, font=f_date, fill=INK)
    rule(draw, 162, thick=4)
    rule(draw, 170, thick=1)


def lead(draw):
    y = 188
    draw.text((MARGIN, y), "THE LEAD", font=font(SERIF_BOLD, 15),
              fill=FAINT)
    y += 26
    f_head = font(SERIF_BOLD, 48)
    lines = wrap(draw, LEAD_HEAD, f_head, CONTENT_W)
    y = draw_lines(draw, MARGIN, y, lines, f_head, 59)
    y += 10
    f_body = font(SERIF, 21)
    lines = wrap(draw, LEAD_BODY, f_body, CONTENT_W)
    y = draw_lines(draw, MARGIN, y, lines, f_body, 28)
    return y + 14


def story_block(draw, x, y, col_w, head, body, head_size, body_size):
    f_head = font(SERIF_BOLD, head_size)
    lines = wrap(draw, head, f_head, col_w)
    y = draw_lines(draw, x, y, lines, f_head, int(head_size * 1.26))
    y += 5
    f_body = font(SERIF, body_size)
    lines = wrap(draw, body, f_body, col_w)
    y = draw_lines(draw, x, y, lines, f_body, int(body_size * 1.38))
    return y


def columns(draw, y):
    # Row 1: three columns with hairline separators.
    gutter = 24
    col_w = (CONTENT_W - 2 * gutter) // 3
    xs = [MARGIN, MARGIN + col_w + gutter, MARGIN + 2 * (col_w + gutter)]
    bottom = y
    for x, (head, body) in zip(xs, ROW1):
        bottom = max(bottom, story_block(draw, x, y, col_w, head, body,
                                         23, 17))
    for gx in (xs[1] - gutter // 2, xs[2] - gutter // 2):
        draw.line([gx, y, gx, bottom], fill=FAINT, width=1)
    y = bottom + 16
    rule(draw, y, thick=1)
    y += 16
    # Row 2: two wider columns.
    col_w2 = (CONTENT_W - gutter) // 2
    xs2 = [MARGIN, MARGIN + col_w2 + gutter]
    bottom = y
    for x, (head, body) in zip(xs2, ROW2):
        bottom = max(bottom, story_block(draw, x, y, col_w2, head, body,
                                         25, 18))
    gx = xs2[1] - gutter // 2
    draw.line([gx, y, gx, bottom], fill=FAINT, width=1)
    return bottom + 16


def briefs(draw, y):
    rule(draw, y, thick=3)
    y += 12
    draw.text((MARGIN, y), "IN BRIEF", font=font(SERIF_BOLD, 18), fill=INK)
    y += 32
    f = font(SERIF, 17)
    for item in BRIEFS:
        draw.text((MARGIN, y), chr(0x25AA), font=f, fill=FAINT)
        lines = wrap(draw, item, f, CONTENT_W - 26)
        y = draw_lines(draw, MARGIN + 26, y, lines, f, 25)
        y += 4
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    masthead(draw)
    y = lead(draw)
    rule(draw, y, thick=1)
    y = columns(draw, y + 16)
    y = briefs(draw, y)
    rule(draw, y + 12, thick=1)
    centered(draw, W / 2, y + 28,
             "All stories reported on 5 December 2026 - sources in "
             "SOURCES.md", font(SERIF, 14), fill=FAINT)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "front-page.png")
    img.save(out)
    print("wrote", out, img.size)


if __name__ == "__main__":
    main()
