"""Small deck kit reproducing the chapter-02 deck style (python-pptx, no speaker notes)."""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

NAVY = "0F1B2D"; BLUE = "2F6BEA"; BLUE_D = "1E4FC2"; BLUE_L = "DDE7FC"; BLUE_B = "B9CCF5"
ORANGE = "E8962E"; ORANGE_D = "8F530A"; ORANGE_L = "FCEBD3"
BG = "F6F8FB"; GREY = "4A5568"; GREY_L = "D3D9E1"; WHITE = "FFFFFF"; MUTED = "AAB4C3"
GREEN = "2E9E6A"; GREEN_L = "DDF3E8"; RED = "C8443C"; RED_L = "FBE3E1"
HEAD = "Space Grotesk"; BODY = "Inter"; MONO = "Courier New"

def rgb(h): return RGBColor.from_string(h)

class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = Inches(13.333)
        self.prs.slide_height = Inches(7.5)

    def slide(self, bg=BG):
        s = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        f = s.background.fill; f.solid(); f.fore_color.rgb = rgb(bg)
        return s

    def save(self, path): self.prs.save(path)

# ---------- primitives ----------
def text(s, x, y, w, h, t, font=BODY, size=14, color=GREY, bold=False, align="l", anchor="t", spacing=None):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    lines = t if isinstance(t, list) else [t]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        if spacing: p.space_after = Pt(spacing)
        r = p.add_run(); r.text = ln
        r.font.name = font; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = rgb(color)
    return tb

def box(s, x, y, w, h, fill=WHITE, line=None, lw=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE, t=None,
        font=BODY, size=14, color=NAVY, bold=True, align="c", anchor="m", sub=None, subsize=None, subcolor=GREY, radius=0.06):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try: sh.adjustments[0] = radius
        except Exception: pass
    if fill is None: sh.fill.background()
    else: sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    if line: sh.line.color.rgb = rgb(line); sh.line.width = Pt(lw)
    else: sh.line.fill.background()
    tf = sh.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.12); tf.margin_top = tf.margin_bottom = Inches(0.05)
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE}[anchor]
    if t is not None:
        lines = t if isinstance(t, list) else [t]
        for i, ln in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER}[align]
            r = p.add_run(); r.text = ln
            r.font.name = font; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = rgb(color)
        if sub:
            p = tf.add_paragraph(); p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER}[align]
            r = p.add_run(); r.text = sub
            r.font.name = BODY; r.font.size = Pt(subsize or max(size - 4, 9)); r.font.bold = False; r.font.color.rgb = rgb(subcolor)
    return sh

def arrow(s, x1, y1, x2, y2, color=NAVY, w=2.0, head=True):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color); c.line.width = Pt(w)
    if head:
        ln = c.line._get_or_add_ln()
        tail = etree.SubElement(ln, qn("a:tailEnd")); tail.set("type", "triangle"); tail.set("w", "med"); tail.set("len", "med")
    return c

def code(s, x, y, w, h, lines, size=13):
    sh = box(s, x, y, w, h, fill=WHITE, line=GREY_L, t=lines, font=MONO, size=size, color=NAVY, bold=False, align="l", anchor="m")
    return sh

def header(s, kicker, title):
    text(s, 0.6, 0.5, 12, 0.3, kicker.upper(), size=12, color=BLUE, bold=True)
    text(s, 0.6, 0.82, 12.1, 0.7, title, font=HEAD, size=34, color=NAVY, bold=True)

def footer(s, t, y=6.2):
    text(s, 0.6, y, 12.1, 0.7, t, size=16, color=GREY)

# ---------- slide templates ----------
def cover(d, chapter, title, subtitle, art=None):
    s = d.slide(NAVY)
    text(s, 0.6, 2.35, 7.0, 0.3, (f"CHAPTER {chapter}" if chapter[0].isdigit() else chapter) + " · ARGO CD", size=12, color="8FB0F5", bold=True)
    text(s, 0.6, 2.75, 7.4, 1.6, title, font=HEAD, size=48, color=WHITE, bold=True, anchor="b")
    text(s, 0.6, 4.45, 7.4, 0.4, subtitle, size=16, color=MUTED)
    if art: art(s)
    return s

def closing(d, sentence, takeaways):
    s = d.slide(BLUE_D)
    text(s, 0.6, 2.3, 12, 0.3, "IN ONE SENTENCE", size=12, color="C9D8FB", bold=True)
    text(s, 0.6, 2.7, 11.5, 1.8, sentence, font=HEAD, size=34 if len(sentence) <= 72 else 28, color=WHITE, bold=True)
    for i, tk in enumerate(takeaways[:3]):
        x = 0.6 + i * 4.1
        arrow(s, x, 4.75, x + 3.8, 4.75, color="8FB0F5", w=1.0, head=False)
        text(s, x, 4.9, 3.8, 0.6, tk, size=14, color=WHITE)
    return s

def two_cards(s, left, right, mid=None, y=1.9, h=3.3):
    """left/right: dict(title, tag, code(list) or body, foot, tone='blue'|'orange'|'green'|'red')"""
    tones = {"blue": (BLUE_L, BLUE, BLUE_D), "orange": (ORANGE_L, ORANGE, ORANGE_D),
             "green": (GREEN_L, GREEN, GREEN), "red": (RED_L, RED, RED)}
    for c, x in ((left, 0.6), (right, 7.73)):
        fill, line, dark = tones[c.get("tone", "blue")]
        box(s, x, y, 5.0, h, fill=fill, line=line)
        text(s, x + 0.35, y + 0.3, 4.3, 0.45, c["title"], font=HEAD, size=22, color=NAVY, bold=True)
        if c.get("tag"): text(s, x + 0.35, y + 0.8, 4.3, 0.35, c["tag"], size=14, color=dark, bold=True)
        if c.get("code"): code(s, x + 0.35, y + 1.3, 4.3, max(h - (2.25 if c.get("foot") else 1.6), 0.8), c["code"])
        elif c.get("body"): text(s, x + 0.35, y + 1.3, 4.3, h - 2.0, c["body"], size=15, color=GREY, spacing=4)
        if c.get("foot"): text(s, x + 0.35, y + h - 0.7, 4.3, 0.4, c["foot"], size=14, color=GREY)
    if mid is not None:
        arrow(s, 5.7, y + h / 2, 7.63, y + h / 2)
        text(s, 5.72, y + h / 2 - 0.8, 1.9, 0.7, mid, size=12, color=NAVY, bold=True, align="c", anchor="b")

def steps(s, items, y=2.0, h=2.6, loop=None, arrows=True, start=1):
    """items: list of (title, body, accent_hex or None)"""
    n = len(items); gap = 0.7 if arrows else 0.3
    w = (12.13 - gap * (n - 1)) / n
    for i, (title, body, accent) in enumerate(items):
        x = 0.6 + i * (w + gap)
        box(s, x, y, w, h, fill=WHITE, line=GREY_L)
        text(s, x + 0.3, y + 0.25, 1.0, 0.5, f"{i + start:02d}", font=HEAD, size=28, color=accent or BLUE, bold=True)
        cpl = (w - 0.6) * 72 / (20 * 0.62)
        tsize = 20 if (n <= 3 and len(title) <= cpl) else 17
        text(s, x + 0.3, y + 0.85, w - 0.6, 0.5, title, font=HEAD, size=tsize, color=NAVY, bold=True)
        text(s, x + 0.3, y + 1.45, w - 0.6, h - 1.6, body, size=14, color=GREY)
        if arrows and i < n - 1:
            arrow(s, x + w + 0.04, y + h / 2, x + w + gap - 0.04, y + h / 2)
    if loop:
        last_x = 0.6 + (n - 1) * (w + gap) + w / 2
        first_x = 0.6 + w / 2
        yb = y + h + 0.55
        arrow(s, last_x, y + h, last_x, yb, color=BLUE, head=False)
        arrow(s, last_x, yb, first_x, yb, color=BLUE, head=False)
        arrow(s, first_x, yb, first_x, y + h + 0.03, color=BLUE)
        text(s, (first_x + last_x) / 2 - 1.75, yb + 0.12, 3.5, 0.35, loop, size=14, color=BLUE, bold=True, align="c")

def lab_cards(s, items, y=1.9, h=4.0, label="WHAT HAPPENS"):
    """items: list of (title, who, result, accent 'blue'|'orange')"""
    n = len(items); gap = 0.23
    w = (12.13 - gap * (n - 1)) / n
    for i, (title, who, result, tone) in enumerate(items):
        x = 0.6 + i * (w + gap)
        warm = tone == "orange"
        box(s, x, y, w, h, fill=ORANGE_L if warm else WHITE, line=ORANGE if warm else GREY_L)
        text(s, x + 0.25, y + 0.25, 1.0, 0.5, f"{i + 1:02d}", font=HEAD, size=28, color=ORANGE if warm else BLUE, bold=True)
        text(s, x + 0.25, y + 0.85, w - 0.5, 0.8, title, font=HEAD, size=18, color=NAVY, bold=True)
        text(s, x + 0.25, y + 1.8, w - 0.5, 0.3, label, size=10, color=GREY, bold=True)
        text(s, x + 0.25, y + 2.08, w - 0.5, 0.6, who, size=14, color=ORANGE_D if warm else BLUE_D, bold=True)
        text(s, x + 0.25, y + 2.75, w - 0.5, h - 2.9, result, size=14, color=GREY)

def chain(s, labels, y, x0=0.6, x1=12.73, h=0.75, fills=None, size=14, gap=0.45, subs=None, line=None):
    n = len(labels); w = (x1 - x0 - gap * (n - 1)) / n
    for i, lb in enumerate(labels):
        x = x0 + i * (w + gap)
        f = (fills or [WHITE] * n)[i]
        ln = line or (ORANGE if f == ORANGE_L else BLUE if f == BLUE_L else GREY_L)
        txtc = WHITE if f in (NAVY, BLUE, BLUE_D, ORANGE, GREEN, RED) else NAVY
        box(s, x, y, w, h, fill=f, line=None if f in (NAVY, BLUE, BLUE_D) else ln, t=lb, size=size, color=txtc,
            sub=(subs[i] if subs else None), subcolor=MUTED if txtc == WHITE else GREY)
        if i < n - 1: arrow(s, x + w + 0.03, y + h / 2, x + w + gap - 0.03, y + h / 2, color=GREY, w=1.25)
    return w

def rows(s, data, y=1.9, col_w=None, row_h=0.62, head_fill=NAVY, x=0.6, size=14):
    """simple table built from boxes: data[0] = header row."""
    cols = len(data[0]); col_w = col_w or [12.13 / cols] * cols
    for r, row in enumerate(data):
        cx = x
        for c, cell in enumerate(row):
            if r == 0:
                box(s, cx, y, col_w[c] - 0.06, row_h, fill=head_fill, t=cell, size=12, color=WHITE, align="l", radius=0.12)
            else:
                mono = cell.startswith("`")
                box(s, cx, y + r * (row_h + 0.08), col_w[c] - 0.06, row_h, fill=WHITE, line=GREY_L,
                    t=cell.strip("`"), size=size - (1 if mono else 0), color=NAVY if (c == 0 or mono) else GREY,
                    bold=(c == 0), align="l", radius=0.12, font=MONO if mono else BODY)
            cx += col_w[c]

def strip_ticks(t): return t.replace("`", "")
