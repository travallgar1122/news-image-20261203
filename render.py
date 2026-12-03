"""Build-time renderer for the make.fun news-image-20261203 entry.

Draws a one-page newspaper front for Thursday, 3 December 2026 and writes
entry.png next to this file. Needs Pillow and the Liberation fonts, so it is
run on the build machine only; the graded main.py just copies the result.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W = H = 1024
MARGIN = 40

PAPER = "#f8f4ec"
INK = "#191919"
SOFT_INK = "#3a3a3a"
MUTED = "#6b665e"
RULE = "#2b2b2b"
ACCENT = "#b3202c"
NAVY = "#1d2b44"

LIB = "/usr/share/fonts/truetype/liberation/"
SERIF_BOLD = LIB + "LiberationSerif-Bold.ttf"
SERIF_ITALIC = LIB + "LiberationSerif-Italic.ttf"
SANS = LIB + "LiberationSans-Regular.ttf"
SANS_BOLD = LIB + "LiberationSans-Bold.ttf"

DATE_LINE = "Thursday, 3 December 2026"
TAGLINE = "The day’s essential stories, on one page"
FOOTER = "Compiled from Reuters, BBC, AP and other wire reports · 3 December 2026"

# Muted, consistent colour per category.
CATEGORY_COLOURS = {
    "UKRAINE WAR": "#b3202c",
    "OBITUARY": "#55524c",
    "HUNGER": "#a8691b",
    "SPACE": "#4a4f8f",
    "ASIA": "#2f7a74",
    "TECHNOLOGY": "#3f7a3a",
    "MIDDLE EAST": "#8a4f2c",
    "MARKETS": "#1d2b44",
}

STORIES = [
    {
        "category": "UKRAINE WAR",
        "place": "KYIV",
        "headline": "Russian Strikes Kill at Least 17; German Embassy Hit",
        "summary": (
            "Russian drones and missiles strike Kyiv and other cities on Wednesday, "
            "killing at least 17 people. A strike on a crowded bus station in Kharkiv "
            "kills six, and a drone blast near the German embassy in Kyiv shatters "
            "windows but hurts no staff."
        ),
    },
    {
        "category": "OBITUARY",
        "place": "OMAHA",
        "headline": "Warren Buffett Dies at 96",
        "summary": (
            "Berkshire Hathaway says its chairman emeritus died peacefully on Tuesday "
            "aged 96. Tributes pour in from Obama, Gates, Dimon and Cook for the "
            "“Oracle of Omaha”, who built Berkshire into a $1.2 trillion company."
        ),
    },
    {
        "category": "HUNGER",
        "place": "NEW YORK",
        "headline": "Famine Warnings “Flashing Red” in Three Countries",
        "summary": (
            "UN chief Guterres warns that famine signs are flashing red in Somalia, "
            "South Sudan and Sudan. More than 19 million people face acute food "
            "insecurity in Sudan, and aid programmes face a $2.8 billion funding gap."
        ),
    },
    {
        "category": "SPACE",
        "place": "WASHINGTON",
        "headline": "Pentagon Confirms China Tested a Space Weapon",
        "summary": (
            "The Pentagon confirms China recently tested a space-based weapon, first "
            "reported by Reuters as a late-October low-orbit test of a kinetic system "
            "able to strike another satellite. Trump says the US is “looking at” it."
        ),
    },
    {
        "category": "ASIA",
        "place": "BEIJING",
        "headline": "Xi and Kim Pledge Deeper China–North Korea Ties",
        "summary": (
            "On the second day of Kim Jong Un’s first state visit to China, Xi and "
            "Kim agree to deepen cooperation. Kim calls ties with China the “most "
            "special, sincere and durable” strategic relationship."
        ),
    },
    {
        "category": "TECHNOLOGY",
        "place": "WASHINGTON",
        "headline": "Nvidia’s Huang Faces Senate Grilling Today",
        "summary": (
            "Nvidia chief Jensen Huang testifies in public today at 10 a.m. ET before "
            "the Senate Banking Committee on export controls, after nearly 12 hours of "
            "closed-door House questioning over how advanced AI chips reached China."
        ),
    },
    {
        "category": "MIDDLE EAST",
        "place": "DUBAI",
        "headline": "Iran Vows to Counter the US Blockade",
        "summary": (
            "Iran says it will soon carry out plans to counter the US blockade, a "
            "senior Revolutionary Guards navy official tells Fars. The plans could "
            "include targeting US military and civilian interests across the region."
        ),
    },
    {
        "category": "MARKETS",
        "place": "NEW YORK",
        "headline": "Fed Set to Raise Rates on 9 December",
        "summary": (
            "All 93 economists in a Reuters poll expect the Fed to lift rates to "
            "4.00–4.25% on 9 December, with most expecting another rise early next "
            "year. Asian shares edge up for a sixth day while Wall Street was mixed "
            "overnight."
        ),
    },
]

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def text_width(fnt, text):
    return fnt.getlength(text)


def wrap(fnt, text, width):
    """Greedy word wrap by measured pixel width."""
    lines, current = [], ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if text_width(fnt, trial) <= width:
            current = trial
        else:
            if not current:
                raise ValueError("word too wide: %r" % word)
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    for line in lines:
        if text_width(fnt, line) > width:
            raise ValueError("line too wide: %r" % line)
    return lines


def line_height(size, factor):
    return int(round(size * factor))


def hex_to_rgb(colour):
    colour = colour.lstrip("#")
    return tuple(int(colour[i:i + 2], 16) for i in (0, 2, 4))


def tint(colour, amount):
    """Mix a colour with the paper tone; amount 0 = paper, 1 = colour."""
    c, p = hex_to_rgb(colour), hex_to_rgb(PAPER)
    return tuple(int(round(p[i] + (c[i] - p[i]) * amount)) for i in range(3))


def draw_lines(draw, x, y, lines, fnt, fill, lh):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


# ---------------------------------------------------------------- chips

CHIP_SIZE = 16
CHIP_H = 22
CHIP_PAD_X = 9


def chip_label(story):
    return "%s · %s" % (story["category"], story["place"])


def draw_chip(draw, x, y, story, fill=None, text_fill="#ffffff"):
    fnt = font(SANS_BOLD, CHIP_SIZE)
    label = chip_label(story)
    w = int(text_width(fnt, label)) + 2 * CHIP_PAD_X
    colour = fill or CATEGORY_COLOURS[story["category"]]
    draw.rounded_rectangle((x, y, x + w, y + CHIP_H), radius=4, fill=colour)
    # vertically centre the cap height inside the chip
    bbox = fnt.getbbox("HX")
    ty = y + (CHIP_H - (bbox[3] - bbox[1])) / 2 - bbox[1]
    draw.text((x + CHIP_PAD_X, ty), label, font=fnt, fill=text_fill)
    return w


# ---------------------------------------------------------------- cards

CARD_PAD_L = 15  # includes the coloured left border
CARD_PAD_R = 9
CARD_PAD_T = 9
CARD_PAD_B = 7
BORDER = 5
CARD_FILL = "#fffdf8"


def card_layout(story, width, head_size, sum_size):
    inner = width - CARD_PAD_L - CARD_PAD_R
    hf = font(SANS_BOLD, head_size)
    sf = font(SANS, sum_size)
    head = wrap(hf, story["headline"], inner)
    summ = wrap(sf, story["summary"], inner)
    hlh = line_height(head_size, 1.1)
    slh = line_height(sum_size, 1.17)
    height = (CARD_PAD_T + CHIP_H + 6 + len(head) * hlh + 4
              + len(summ) * slh + CARD_PAD_B)
    return {"head": head, "summ": summ, "hf": hf, "sf": sf,
            "hlh": hlh, "slh": slh, "height": height}


def draw_card(draw, box, story, lay):
    x0, y0, x1, y1 = box
    colour = CATEGORY_COLOURS[story["category"]]
    draw.rectangle(box, fill=CARD_FILL, outline=tint(INK, 0.18))
    draw.rectangle((x0, y0, x0 + BORDER - 1, y1), fill=colour)
    x = x0 + CARD_PAD_L
    y = y0 + CARD_PAD_T
    draw_chip(draw, x, y, story)
    y += CHIP_H + 6
    y = draw_lines(draw, x, y, lay["head"], lay["hf"], INK, lay["hlh"]) + 4
    y = draw_lines(draw, x, y, lay["summ"], lay["sf"], SOFT_INK, lay["slh"])
    assert y + CARD_PAD_B <= y1 + 1, ("card overflow", story["headline"], y, y1)


# ---------------------------------------------------------------- lead

LEAD_PAD_X = 22
LEAD_PAD_T = 12
LEAD_PAD_B = 10
MOTIF_W = 96


def lead_layout(story, width, head_size, sum_size):
    inner = width - 2 * LEAD_PAD_X - MOTIF_W
    hf = font(SERIF_BOLD, head_size)
    sf = font(SANS, sum_size)
    head = wrap(hf, story["headline"], inner)
    summ = wrap(sf, story["summary"], inner)
    hlh = line_height(head_size, 1.1)
    slh = line_height(sum_size, 1.2)
    height = (LEAD_PAD_T + CHIP_H + 8 + len(head) * hlh + 6
              + len(summ) * slh + LEAD_PAD_B)
    return {"head": head, "summ": summ, "hf": hf, "sf": sf,
            "hlh": hlh, "slh": slh, "height": height}


def draw_marker(draw, cx, cy):
    """A strike marker: concentric rings around a map pin."""
    for r, a in ((40, 0.14), (29, 0.26), (18, 0.42)):
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=tint(ACCENT, a))
    red = hex_to_rgb(ACCENT)
    pr = 11
    top = cy - 24
    draw.polygon([(cx - pr + 1, top + pr + 3), (cx + pr - 1, top + pr + 3),
                  (cx, top + 2 * pr + 13)], fill=red)
    draw.ellipse((cx - pr, top, cx + pr, top + 2 * pr), fill=red)
    draw.ellipse((cx - 4, top + pr - 4, cx + 4, top + pr + 4), fill=PAPER)


def draw_lead(draw, box, story, lay):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=tint(ACCENT, 0.08))
    draw.rectangle((x0, y0, x0 + BORDER, y1), fill=ACCENT)
    x = x0 + LEAD_PAD_X
    y = y0 + LEAD_PAD_T
    w = draw_chip(draw, x, y, story)
    lf = font(SANS_BOLD, 14)
    draw.text((x + w + 12, y + 4), "LEAD STORY", font=lf, fill=ACCENT)
    y += CHIP_H + 8
    y = draw_lines(draw, x, y, lay["head"], lay["hf"], INK, lay["hlh"]) + 6
    y = draw_lines(draw, x, y, lay["summ"], lay["sf"], SOFT_INK, lay["slh"])
    assert y + LEAD_PAD_B <= y1 + 1, ("lead overflow", y, y1)
    cx = x1 - LEAD_PAD_X - MOTIF_W // 2 + 6
    cy = (y0 + y1) // 2 - 8
    draw_marker(draw, cx, cy)
    lbl = font(SANS_BOLD, 15)
    tw = text_width(lbl, "KYIV")
    draw.text((cx - tw / 2, cy + 46), "KYIV", font=lbl, fill=ACCENT)


# ---------------------------------------------------------------- closing band

BAND_PAD_X = 19
BAND_PAD_T = 12
BAND_PAD_B = 11


def band_layout(story, width, head_size, sum_size):
    inner = width - 2 * BAND_PAD_X
    hf = font(SANS_BOLD, head_size)
    sf = font(SANS, sum_size)
    chip_w = int(text_width(font(SANS_BOLD, CHIP_SIZE), chip_label(story))) + 2 * CHIP_PAD_X
    head = wrap(hf, story["headline"], inner - chip_w - 14)
    summ = wrap(sf, story["summary"], inner)
    hlh = line_height(head_size, 1.12)
    slh = line_height(sum_size, 1.2)
    top_row = max(CHIP_H, len(head) * hlh)
    height = BAND_PAD_T + top_row + 7 + len(summ) * slh + BAND_PAD_B
    return {"head": head, "summ": summ, "hf": hf, "sf": sf, "hlh": hlh,
            "slh": slh, "height": height, "chip_w": chip_w, "top_row": top_row}


def draw_band(draw, box, story, lay):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=NAVY)
    x = x0 + BAND_PAD_X
    y = y0 + BAND_PAD_T
    # centre the chip on the headline's cap height
    cap = lay["hf"].getbbox("H")
    cap_mid = y + (cap[1] + cap[3]) / 2
    draw_chip(draw, x, int(round(cap_mid - CHIP_H / 2)), story,
              fill="#e9dcc0", text_fill=NAVY)
    draw_lines(draw, x + lay["chip_w"] + 14, y, lay["head"], lay["hf"],
               "#ffffff", lay["hlh"])
    y += lay["top_row"] + 7
    y = draw_lines(draw, x, y, lay["summ"], lay["sf"], "#e3e7ef", lay["slh"])
    assert y + BAND_PAD_B <= y1 + 1, ("band overflow", y, y1)


# ---------------------------------------------------------------- masthead

TITLE = "THE WORLD IN ONE IMAGE"


def draw_centered(draw, y, text, fnt, fill):
    """Draw text centred horizontally with its ink top at y; return ink box."""
    bbox = fnt.getbbox(text)
    w = bbox[2] - bbox[0]
    x = (W - w) / 2
    draw.text((x - bbox[0], y - bbox[1]), text, font=fnt, fill=fill)
    return x, y, x + w, y + bbox[3] - bbox[1]


def draw_masthead(draw, top, title_size, date_size):
    draw.rectangle((MARGIN, top, W - MARGIN, top + 2), fill=RULE)
    draw.rectangle((MARGIN, top + 5, W - MARGIN, top + 5), fill=RULE)
    y = top + 14
    tf = font(SERIF_BOLD, title_size)
    assert text_width(tf, TITLE) <= W - 2 * MARGIN
    _, _, _, bottom = draw_centered(draw, y, TITLE, tf, INK)
    y = bottom + 11

    df = font(SERIF_BOLD, date_size)
    dx0, dy0, dx1, dy1 = draw_centered(draw, y, DATE_LINE, df, ACCENT)
    mid = (dy0 + dy1) // 2
    rule = tint(INK, 0.35)
    draw.rectangle((MARGIN, mid, dx0 - 18, mid), fill=rule)
    draw.rectangle((dx1 + 18, mid, W - MARGIN, mid), fill=rule)
    y = dy1 + 8

    sf = font(SERIF_ITALIC, 16)
    _, _, _, bottom = draw_centered(draw, y, TAGLINE, sf, MUTED)
    y = bottom + 9
    draw.rectangle((MARGIN, y, W - MARGIN, y), fill=RULE)
    draw.rectangle((MARGIN, y + 3, W - MARGIN, y + 5), fill=RULE)
    return y + 6


# ---------------------------------------------------------------- page

TOP = 16
GAP = 9  # minimum vertical gap between blocks
COL_GAP = 14

# Type-size candidates, largest first:
# (card head, card summary, lead head, lead summary, band head, band summary)
SIZE_STEPS = [
    (26, 19, 36, 20, 26, 19),
    (26, 18, 34, 19, 26, 18),
    (25, 17, 34, 18, 25, 18),
    (24, 17, 34, 18, 25, 18),
    (24, 17, 32, 18, 24, 17),
    (24, 17, 32, 17, 24, 17),
]


def plan(content_w, col_w, sizes, masthead_bottom, bottom):
    chs, css, lhs, lss, bhs, bss = sizes
    lead = lead_layout(STORIES[0], content_w, lhs, lss)
    band = band_layout(STORIES[7], content_w, bhs, bss)
    cards = [card_layout(s, col_w, chs, css) for s in STORIES[1:7]]
    rows = [max(cards[2 * r]["height"], cards[2 * r + 1]["height"]) for r in range(3)]
    used = lead["height"] + band["height"] + sum(rows) + 5 * GAP
    slack = (bottom - masthead_bottom) - used
    return lead, band, cards, rows, slack


def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    content_w = W - 2 * MARGIN
    col_w = (content_w - COL_GAP) // 2

    y = draw_masthead(draw, TOP, 54, 29)

    ff = font(SANS, 15)
    fb = ff.getbbox(FOOTER)
    footer_y = H - 14 - (fb[3] - fb[1])
    draw_centered(draw, footer_y, FOOTER, ff, MUTED)
    bottom = footer_y - 12  # the band ends here

    for sizes in SIZE_STEPS:
        lead, band, cards, rows, slack = plan(content_w, col_w, sizes, y, bottom)
        if slack >= 0:
            break
    else:
        raise SystemExit("layout does not fit at any size")
    print("sizes", sizes, "slack", slack, "rows", rows,
          "lead", lead["height"], "band", band["height"])

    # Share the slack: a little more height for each block, the rest as gaps.
    extra_block = min(slack // 5, 12)
    gap = GAP + (slack - 5 * extra_block) // 5

    y += gap
    lead_box = (MARGIN, y, W - MARGIN, y + lead["height"] + extra_block)
    draw_lead(draw, lead_box, STORIES[0], lead)
    y = lead_box[3] + gap
    for r in range(3):
        rh = rows[r] + extra_block
        for c in range(2):
            x0 = MARGIN + c * (col_w + COL_GAP)
            draw_card(draw, (x0, y, x0 + col_w, y + rh), STORIES[1 + 2 * r + c],
                      cards[2 * r + c])
        y += rh + gap
    band_box = (MARGIN, bottom - band["height"] - extra_block, W - MARGIN, bottom)
    assert band_box[1] >= y - 1, ("band overlaps grid", band_box[1], y)
    draw_band(draw, band_box, STORIES[7], band)

    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    render()
