"""Builds a PDF book from the Vaííčko wiki (Markdown files NN-*.md).

Usage: python book/build_book.py [--fw-version 3.0.7] [--out book/Vaiicko-dokumentacia.pdf]
See book/README.txt for setup.
"""
import argparse
import glob
import io
import os
import re
import urllib.parse
import urllib.request
import zipfile
from datetime import date
from xml.sax.saxutils import escape

from markdown_it import MarkdownIt
from pygments import lex
from pygments.lexers import (HtmlPhpLexer, JavascriptLexer, JsonLexer, PhpLexer, SqlLexer, TextLexer,
                             YamlLexer)
from pygments.styles import get_style_by_name
from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame, Image, KeepTogether, ListFlowable, ListItem, NextPageTemplate,
                                PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle, XPreformatted)
from reportlab.platypus.tableofcontents import TableOfContents

BOOK_DIR = os.path.dirname(os.path.abspath(__file__))
FONTS_URL = 'https://github.com/dejavu-fonts/dejavu-fonts/releases/download/version_2_37/dejavu-fonts-ttf-2.37.zip'


def parse_args():
    parser = argparse.ArgumentParser(description='Vygeneruje PDF knihu z Markdown stránok wiki frameworku Vaííčko.')
    parser.add_argument('--wiki', default=os.path.dirname(BOOK_DIR), help='adresár so stránkami wiki (NN-*.md)')
    parser.add_argument('--out', default=os.path.join(BOOK_DIR, 'Vaiicko-dokumentacia.pdf'), help='výstupný PDF súbor')
    parser.add_argument('--fw-version', default='3.0.7', help='verzia frameworku uvedená na obálke')
    parser.add_argument('--fonts', default=os.path.join(BOOK_DIR, 'fonts'), help='adresár s fontmi DejaVu')
    parser.add_argument('--logo', default=os.path.join(BOOK_DIR, 'vaiicko_logo.png'), help='logo na obálke')
    return parser.parse_args()


def ensure_fonts(font_dir):
    """Downloads the DejaVu fonts (needed for Slovak diacritics) if they are missing."""
    if os.path.exists(os.path.join(font_dir, 'DejaVuSans.ttf')):
        return
    print('Sťahujem fonty DejaVu do', font_dir)
    os.makedirs(font_dir, exist_ok=True)
    with urllib.request.urlopen(FONTS_URL) as response:
        archive = zipfile.ZipFile(io.BytesIO(response.read()))
    for name in archive.namelist():
        if name.endswith('.ttf') and '/ttf/' in name:
            with open(os.path.join(font_dir, os.path.basename(name)), 'wb') as fh:
                fh.write(archive.read(name))


ARGS = parse_args()
WIKI_DIR, FONT_DIR, LOGO, OUT, FW_VERSION = ARGS.wiki, ARGS.fonts, ARGS.logo, ARGS.out, ARGS.fw_version
ensure_fonts(FONT_DIR)

# ---------------------------------------------------------------- fonts
for name, file in {
    'Serif': 'DejaVuSerif.ttf', 'Serif-B': 'DejaVuSerif-Bold.ttf', 'Serif-I': 'DejaVuSerif-Italic.ttf',
    'Serif-BI': 'DejaVuSerif-BoldItalic.ttf', 'Sans': 'DejaVuSans.ttf', 'Sans-B': 'DejaVuSans-Bold.ttf',
    'Sans-I': 'DejaVuSans-Oblique.ttf', 'Sans-BI': 'DejaVuSans-BoldOblique.ttf', 'Mono': 'DejaVuSansMono.ttf',
    'Mono-B': 'DejaVuSansMono-Bold.ttf',
}.items():
    pdfmetrics.registerFont(TTFont(name, os.path.join(FONT_DIR, file)))
pdfmetrics.registerFontFamily('Serif', normal='Serif', bold='Serif-B', italic='Serif-I', boldItalic='Serif-BI')
pdfmetrics.registerFontFamily('Sans', normal='Sans', bold='Sans-B', italic='Sans-I', boldItalic='Sans-BI')
pdfmetrics.registerFontFamily('Mono', normal='Mono', bold='Mono-B', italic='Mono', boldItalic='Mono-B')

# ---------------------------------------------------------------- page geometry and colors
PAGE_W, PAGE_H = A4
MARGIN_L = MARGIN_R = 20 * mm
MARGIN_T, MARGIN_B = 22 * mm, 20 * mm
AVAIL_W = PAGE_W - MARGIN_L - MARGIN_R

ACCENT = colors.HexColor('#1f5f8b')
TEXT = colors.HexColor('#1d2329')
MUTED = colors.HexColor('#6a737d')
CODE_BG = colors.HexColor('#f6f8fa')
CODE_BORDER = colors.HexColor('#d0d7de')
INLINE_CODE = '#9c2a1b'
LINK = '#1a5fb4'

CALLOUTS = {  # first bold word of a blockquote -> (border, background)
    'pozor': ('#c9372c', '#fdf2f1'),
    'základné pravidlo': ('#c9372c', '#fdf2f1'),
    'poznámka': ('#2f6fbf', '#eef4fc'),
    'tip': ('#2e8b57', '#eef8f1'),
}

# ---------------------------------------------------------------- styles
body = ParagraphStyle('body', fontName='Serif', fontSize=9.8, leading=14.2, textColor=TEXT, spaceAfter=6)
h1 = ParagraphStyle('h1', fontName='Sans-B', fontSize=22, leading=27, textColor=ACCENT, spaceAfter=16)
chapter_label = ParagraphStyle('chlabel', fontName='Sans', fontSize=10.5, leading=13, textColor=MUTED, spaceAfter=2)
h2 = ParagraphStyle('h2', fontName='Sans-B', fontSize=14, leading=18, textColor=ACCENT, spaceBefore=14, spaceAfter=6,
                    keepWithNext=1)
h3 = ParagraphStyle('h3', fontName='Sans-B', fontSize=11.5, leading=15, textColor=TEXT, spaceBefore=10, spaceAfter=4,
                    keepWithNext=1)
h4 = ParagraphStyle('h4', fontName='Sans-B', fontSize=10.2, leading=13.5, textColor=TEXT, spaceBefore=8,
                    spaceAfter=3, keepWithNext=1)
cell = ParagraphStyle('cell', fontName='Sans', fontSize=8.2, leading=10.6, textColor=TEXT)
cell_head = ParagraphStyle('cellh', parent=cell, fontName='Sans-B')
caption = ParagraphStyle('caption', fontName='Serif-I', fontSize=8.5, leading=11, textColor=MUTED,
                         alignment=TA_CENTER, spaceBefore=3, spaceAfter=10)
CODE_FONT_SIZE = 7.6
code_style = ParagraphStyle('code', fontName='Mono', fontSize=CODE_FONT_SIZE, leading=9.7, textColor=TEXT,
                            backColor=CODE_BG, borderColor=CODE_BORDER, borderWidth=0.5,
                            borderPadding=(5, 6, 5, 6), leftIndent=6, rightIndent=6, spaceBefore=7, spaceAfter=9)
toc_styles = [
    ParagraphStyle('toc0', fontName='Sans-B', fontSize=10.2, leading=13, spaceBefore=5, textColor=TEXT),
    ParagraphStyle('toc1', fontName='Serif', fontSize=8.9, leading=11.2, leftIndent=18, textColor=TEXT),
]

PYGMENTS_STYLE = get_style_by_name('default')


# ---------------------------------------------------------------- inline markdown -> reportlab markup
def chapter_key(page_name):
    return 'ch-' + page_name[:2]


def heading_key(text):
    """Anchor name for a heading, derived from its GitHub slug (e.g. #bezpečný-výpis-dát-funkciou-e)."""
    slug = re.sub(r'[^\w\- ]', '', text.strip().lower()).replace(' ', '-')
    return 's-' + slug.encode('utf-8').hex()


def render_inline(token, page_names):
    out = []
    for child in token.children or []:
        t = child.type
        if t == 'text':
            out.append(escape(child.content))
        elif t == 'code_inline':
            out.append(f'<font face="Mono" size="{body.fontSize * 0.86:.1f}" color="{INLINE_CODE}">'
                       f'{escape(child.content)}</font>')
        elif t == 'strong_open':
            out.append('<b>')
        elif t == 'strong_close':
            out.append('</b>')
        elif t == 'em_open':
            out.append('<i>')
        elif t == 'em_close':
            out.append('</i>')
        elif t == 'link_open':
            href = child.attrs.get('href', '')
            if href in page_names:
                out.append(f'<a href="#{chapter_key(href)}" color="{LINK}">')
            elif href.startswith('#'):
                out.append(f'<a href="#{heading_key(urllib.parse.unquote(href[1:]).replace("-", " "))}" color="{LINK}">')
            else:
                out.append(f'<a href="{escape(href)}" color="{LINK}">')
        elif t == 'link_close':
            out.append('</a>')
        elif t == 'softbreak':
            out.append(' ')
        elif t == 'hardbreak':
            out.append('<br/>')
        elif t == 'html_inline':
            out.append(escape(child.content))
        elif t == 'image':
            out.append(escape(child.content))
    return ''.join(out)


# ---------------------------------------------------------------- code blocks
def lexer_for(lang, code):
    lang = (lang or '').strip().lower()
    if lang == 'php':
        if '?>' in code or '<?=' in code:
            return HtmlPhpLexer()
        return PhpLexer(startinline=not code.lstrip().startswith('<?php'))
    return {'sql': SqlLexer, 'json': JsonLexer, 'javascript': JavascriptLexer, 'js': JavascriptLexer,
            'yaml': YamlLexer}.get(lang, TextLexer)()


def token_color(ttype):
    while ttype is not None:
        try:
            style = PYGMENTS_STYLE.style_for_token(ttype)
        except KeyError:  # token type unknown to the style
            ttype = ttype.parent
            continue
        if style['color']:
            return '#' + style['color'], style['bold']
        ttype = ttype.parent
    return None, False


class UnsplittablePre(XPreformatted):
    """Code block that is moved to the next page as a whole instead of being split.

    Unlike KeepTogether, it still works with keepWithNext of the preceding paragraph.
    """

    def split(self, availWidth, availHeight):
        return []


def code_block(code, lang, width):
    code = code.rstrip('\n')
    max_chars = int((width - code_style.leftIndent - code_style.rightIndent - 12) / (CODE_FONT_SIZE * 0.602))
    lines, current, length = [], [], 0
    for ttype, value in lex(code, lexer_for(lang, code)):
        color, bold = token_color(ttype)
        parts = value.split('\n')
        for idx, part in enumerate(parts):
            if idx > 0:
                lines.append(current)
                current, length = [], 0
            while part:
                room = max_chars - length
                if len(part) <= room:
                    current.append((part, color, bold))
                    length += len(part)
                    part = ''
                else:  # wrap a too long line, continuation is marked with an arrow
                    current.append((part[:room], color, bold))
                    lines.append(current)
                    current, length = [('↪ ', '#999999', False)], 2
                    part = part[room:]
    lines.append(current)
    if lines and not any(text.strip() for text, _, _ in lines[-1]):
        lines.pop()

    markup = []
    for line in lines:
        segs = []
        for text, color, bold in line:
            text = escape(text)
            if bold:
                text = f'<b>{text}</b>'
            if color:
                text = f'<font color="{color}">{text}</font>'
            segs.append(text)
        markup.append(''.join(segs))
    # short blocks are never split between pages (a single line on the next page is hard to read)
    cls = UnsplittablePre if len(markup) <= 15 else XPreformatted
    return cls('\n'.join(markup), code_style)


# ---------------------------------------------------------------- mermaid sequence diagram
def mermaid_sequence(source, width):
    participants, events = [], []
    for raw in source.splitlines():
        line = raw.strip()
        if not line or line == 'sequenceDiagram':
            continue
        m = re.match(r'participant\s+(\w+)(?:\s+as\s+(.+))?$', line)
        if m:
            participants.append((m.group(1), m.group(2) or m.group(1)))
            continue
        m = re.match(r'(\w+)\s*(-->>|->>)\s*(\w+)\s*:\s*(.*)$', line)
        if m:
            events.append(('msg', m.group(1), m.group(3), m.group(4), m.group(2) == '-->>'))
            continue
        m = re.match(r'Note\s+(?:over|left of|right of)\s+([\w\s,]+?)\s*:\s*(.*)$', line)
        if m:
            events.append(('note', [x.strip() for x in m.group(1).split(',')], m.group(2)))
            continue
        m = re.match(r'(alt|else)\s*(.*)$', line)
        if m:
            events.append((m.group(1), m.group(2)))
        elif line == 'end':
            events.append(('end',))

    font, fsize, line_h = 'Sans', 7.2, 8.6
    head_h, top_pad = 30, 8
    col = width / len(participants)
    x_of = {pid: col * (i + 0.5) for i, (pid, _) in enumerate(participants)}

    def wrap(text, max_w):
        words, rows, cur = text.split(), [], ''
        for w in words:
            cand = (cur + ' ' + w).strip()
            if pdfmetrics.stringWidth(cand, font, fsize) <= max_w or not cur:
                cur = cand
            else:
                rows.append(cur)
                cur = w
        return rows + [cur]

    # layout: text rows of every message / note decide the vertical space it needs
    layout = []
    for ev in events:
        if ev[0] == 'msg':
            _, a, b, text, _ = ev
            if a == b:  # message to itself: loop on the right side of the lifeline
                rows = wrap(text, col - 22)
                layout.append((ev, rows, 14 + len(rows) * line_h))
            else:
                rows = wrap(text, max(abs(x_of[b] - x_of[a]) - 10, col - 10))
                layout.append((ev, rows, 12 + len(rows) * line_h))
        elif ev[0] == 'note':
            xs = [x_of[pid] for pid in ev[1]]
            note_w = max(max(xs) - min(xs) + col * 0.8, col * 0.9)
            rows = wrap(ev[2], note_w - 8)
            layout.append((ev, rows, 10 + len(rows) * line_h))
        else:
            layout.append((ev, None, 15))

    height = top_pad + head_h + 12 + sum(h for _, _, h in layout) + 10
    d = Drawing(width, height)

    y_top = height - top_pad
    for pid, label in participants:  # participant boxes and lifelines
        bw = col - 8
        d.add(Rect(x_of[pid] - bw / 2, y_top - head_h, bw, head_h, fillColor=colors.HexColor('#e8f0f8'),
                   strokeColor=ACCENT, strokeWidth=0.7, rx=3, ry=3))
        rows = wrap(label, bw - 6)
        for i, row in enumerate(rows):
            y = y_top - head_h / 2 + (len(rows) - 1) * 4.5 - i * 9 - 2.5
            d.add(String(x_of[pid], y, row, fontName='Sans-B', fontSize=fsize, textAnchor='middle'))
        d.add(Line(x_of[pid], y_top - head_h, x_of[pid], 6, strokeColor=colors.HexColor('#9aa5b1'),
                   strokeWidth=0.6, strokeDashArray=[3, 2]))

    def text_rows(rows, cx, y_base, anchor='middle'):
        """Draws text rows on a white background, the last row is placed at y_base."""
        tw = max(pdfmetrics.stringWidth(r, font, fsize) for r in rows)
        bx = cx - tw / 2 if anchor == 'middle' else cx
        d.add(Rect(bx - 2, y_base - 1.3, tw + 4, len(rows) * line_h + 0.5, fillColor=colors.white,
                   strokeColor=None))
        for i, row in enumerate(rows):
            d.add(String(cx, y_base + (len(rows) - 1 - i) * line_h, row, fontName=font, fontSize=fsize,
                         textAnchor=anchor))

    y = y_top - head_h - 12
    left, right = 3, width - 3
    alt_start = None
    for ev, rows, h in layout:
        if ev[0] == 'msg':
            _, a, b, text, dashed = ev
            y -= h
            x1, x2 = x_of[a], x_of[b]
            dash = [3, 2] if dashed else None
            if a == b:
                loop_w = 14
                y2 = y + 6
                y1 = y2 + 8
                d.add(Line(x1, y1, x1 + loop_w, y1, strokeColor=TEXT, strokeWidth=0.8, strokeDashArray=dash))
                d.add(Line(x1 + loop_w, y1, x1 + loop_w, y2, strokeColor=TEXT, strokeWidth=0.8, strokeDashArray=dash))
                d.add(Line(x1 + loop_w, y2, x1 + 4, y2, strokeColor=TEXT, strokeWidth=0.8, strokeDashArray=dash))
                d.add(Polygon([x1, y2, x1 + 6, y2 + 2.6, x1 + 6, y2 - 2.6], fillColor=TEXT,
                              strokeColor=TEXT, strokeWidth=0.3))
                text_rows(rows, x1 + loop_w + 4, y1 - 2.5 - (len(rows) - 1) * line_h / 2, anchor='start')
            else:
                direction = 1 if x2 > x1 else -1
                d.add(Line(x1, y, x2 - direction * 4, y, strokeColor=TEXT, strokeWidth=0.8, strokeDashArray=dash))
                d.add(Polygon([x2, y, x2 - direction * 6, y + 2.6, x2 - direction * 6, y - 2.6], fillColor=TEXT,
                              strokeColor=TEXT, strokeWidth=0.3))
                text_rows(rows, (x1 + x2) / 2, y + 3.5)
        elif ev[0] == 'note':
            y -= h
            xs = [x_of[pid] for pid in ev[1]]
            note_w = max(max(xs) - min(xs) + col * 0.8, col * 0.9)
            cx = (min(xs) + max(xs)) / 2
            nx = min(max(cx - note_w / 2, left), right - note_w)
            box_h = len(rows) * line_h + 4
            d.add(Rect(nx, y + 2, note_w, box_h, fillColor=colors.HexColor('#fff8dc'),
                       strokeColor=colors.HexColor('#c9b458'), strokeWidth=0.6))
            for i, row in enumerate(rows):
                d.add(String(nx + note_w / 2, y + 4.5 + (len(rows) - 1 - i) * line_h, row, fontName='Sans-I',
                             fontSize=fsize, textAnchor='middle'))
        elif ev[0] == 'alt':
            y -= 15
            alt_start = y + 11
            d.add(String(left + 4, y, 'alt', fontName='Sans-B', fontSize=fsize, fillColor=ACCENT))
            d.add(String(left + 22, y, f'[{ev[1]}]', fontName='Sans-I', fontSize=fsize, fillColor=MUTED))
        elif ev[0] == 'else':
            y -= 15
            d.add(Line(left, y + 9, right, y + 9, strokeColor=ACCENT, strokeWidth=0.6, strokeDashArray=[4, 2]))
            d.add(String(left + 4, y, f'[{ev[1]}]', fontName='Sans-I', fontSize=fsize, fillColor=MUTED))
        elif ev[0] == 'end' and alt_start is not None:
            y -= 15
            d.add(Rect(left, y + 8, right - left, alt_start - y - 8, fillColor=None, strokeColor=ACCENT,
                       strokeWidth=0.7))
            alt_start = None
    return d


# ---------------------------------------------------------------- block markdown -> flowables
def find_close(tokens, i):
    close = tokens[i].type.replace('_open', '_close')
    for k in range(i + 1, len(tokens)):
        if tokens[k].type == close and tokens[k].level == tokens[i].level:
            return k
    raise ValueError('Unclosed ' + tokens[i].type)


class Heading(Paragraph):
    """Paragraph that registers itself in the outline and table of contents."""

    def __init__(self, text, style, level, key, toc_text):
        super().__init__(f'<a name="{key}"/>{text}', style)
        self.toc = (level, toc_text, key)


def image_flowable(src, alt, width):
    from PIL import Image as PILImage
    path = os.path.join(WIKI_DIR, src)
    with PILImage.open(path) as im:
        w, h = im.size
    draw_w = min(width * 0.92, w * 0.62)
    img = Image(path, width=draw_w, height=draw_w * h / w)
    table = Table([[img]], colWidths=[draw_w + 2])
    table.setStyle(TableStyle([('BOX', (0, 0), (-1, -1), 0.5, CODE_BORDER), ('LEFTPADDING', (0, 0), (-1, -1), 1),
                               ('RIGHTPADDING', (0, 0), (-1, -1), 1), ('TOPPADDING', (0, 0), (-1, -1), 1),
                               ('BOTTOMPADDING', (0, 0), (-1, -1), 1)]))
    return KeepTogether([Spacer(1, 4), table, Paragraph(escape(alt), caption)])


def build_table(tokens, width, page_names):
    rows, row, header_rows = [], None, 0
    in_head = False
    for k, t in enumerate(tokens):
        if t.type == 'thead_open':
            in_head = True
        elif t.type == 'thead_close':
            in_head = False
        elif t.type == 'tr_open':
            row = []
        elif t.type == 'tr_close':
            rows.append(row)
            header_rows += 1 if in_head else 0
        elif t.type in ('th_open', 'td_open'):
            inline = tokens[k + 1]
            style = cell_head if t.type == 'th_open' else cell
            row.append((render_inline(inline, page_names), style, len(inline.content), inline.content))
    ncols = max(len(r) for r in rows)
    weights = []
    for c in range(ncols):
        lengths = [r[c][2] for r in rows if c < len(r)]
        weights.append(min(max(lengths) if lengths else 1, 70) + 6)
    total = sum(weights)
    widths = [max(width * w / total, width * 0.12) for w in weights]
    scale = width / sum(widths)
    widths = [w * scale for w in widths]

    # a column must not be narrower than its longest word, otherwise words (e.g. long identifiers) are split
    def word_width(word):
        if word.startswith('`') or word.endswith('`'):
            return pdfmetrics.stringWidth(word.strip('`'), 'Mono', body.fontSize * 0.86)
        return pdfmetrics.stringWidth(word.strip('*_'), 'Sans-B', cell.fontSize)

    min_widths = []
    for c in range(ncols):
        words = [w for r in rows if c < len(r) for w in r[c][3].split()]
        longest = max((word_width(w) for w in words), default=0)
        min_widths.append(min(longest + 11, width * 0.45))
    for _ in range(5):
        short = [c for c in range(ncols) if widths[c] < min_widths[c] - 0.1]
        if not short:
            break
        for c in short:
            widths[c] = min_widths[c]
        rest = [c for c in range(ncols) if c not in short]
        free = width - sum(widths[c] for c in short)
        rest_total = sum(widths[c] for c in rest) or 1
        for c in rest:
            widths[c] = max(widths[c] * free / rest_total, min_widths[c])
    scale = width / sum(widths)
    widths = [w * scale for w in widths]
    data = [[Paragraph(text, style) for text, style, _, _ in r] + [''] * (ncols - len(r)) for r in rows]
    table = Table(data, colWidths=widths, repeatRows=header_rows, hAlign='LEFT')
    table.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#c8cdd3')),
        ('BACKGROUND', (0, 0), (-1, header_rows - 1), colors.HexColor('#e9eef4')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5), ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 5), ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ] + [('BACKGROUND', (0, r), (-1, r), colors.HexColor('#fafbfc')) for r in range(header_rows + 1, len(rows), 2)]))
    return [Spacer(1, 3), table, Spacer(1, 9)]


class Renderer:
    def __init__(self, page_names):
        self.page_names = page_names
        self.counter = 0

    def key(self):
        self.counter += 1
        return f'h{self.counter}'

    def blocks(self, tokens, width, chapter_no=None, in_list=False):
        out, i = [], 0
        while i < len(tokens):
            t = tokens[i]
            if t.type == 'heading_open':
                level = int(t.tag[1])
                text = render_inline(tokens[i + 1], self.page_names)
                plain = tokens[i + 1].content.replace('__', '').replace('`', '')
                if level == 1:
                    key = 'ch-' + chapter_no[0]
                    out.append(Paragraph(f'Kapitola {chapter_no[1]}', chapter_label))
                    out.append(Heading(text, h1, 0, key, f'{chapter_no[1]}. {plain}'))
                else:
                    style = {2: h2, 3: h3}.get(level, h4)
                    text = f'<a name="{heading_key(plain)}"/>{text}'
                    # start a new page if there is no room for the heading and a few lines of its content
                    out.append(CondPageBreak(90 if level == 2 else 70))
                    out.append(Heading(text, style, 1 if level == 2 else None, self.key(), plain))
                i += 3
            elif t.type == 'paragraph_open':
                inline = tokens[i + 1]
                kids = inline.children or []
                if len(kids) == 1 and kids[0].type == 'image':
                    out.append(image_flowable(kids[0].attrs['src'], kids[0].content, width))
                else:
                    text = render_inline(inline, self.page_names)
                    checkbox = re.match(r'\[( |x)\]\s', inline.content)
                    if in_list and checkbox:
                        text = text[4:]
                    style = body if not in_list else ParagraphStyle('li', parent=body, spaceAfter=2)
                    # a sentence introducing an example ("... takto:") stays on the same page as the example
                    if inline.content.rstrip().endswith(':'):
                        style = ParagraphStyle('intro', parent=style, keepWithNext=1)
                        # lists are not joined by keepWithNext, so keep room for the sentence and the first items
                        if i + 3 < len(tokens) and tokens[i + 3].type in ('bullet_list_open', 'ordered_list_open'):
                            out.append(CondPageBreak(75))
                    out.append(Paragraph(text, style))
                i += 3
            elif t.type in ('fence', 'code_block'):
                lang = (t.info or '').strip().lower()
                if lang == 'mermaid':
                    out.append(Spacer(1, 6))
                    out.append(mermaid_sequence(t.content, width))
                    out.append(Paragraph('Spracovanie žiadosti vo frameworku', caption))
                else:
                    out.append(code_block(t.content, lang, width))
                    out.append(Spacer(1, 4))
                i += 1
            elif t.type in ('bullet_list_open', 'ordered_list_open'):
                j = find_close(tokens, i)
                out.append(self.list_flowable(tokens, i, j, width))
                i = j + 1
            elif t.type == 'blockquote_open':
                j = find_close(tokens, i)
                out.append(self.callout(tokens[i + 1:j], width))
                i = j + 1
            elif t.type == 'table_open':
                j = find_close(tokens, i)
                out.extend(build_table(tokens[i + 1:j], width, self.page_names))
                i = j + 1
            else:
                i += 1
        return out

    def list_flowable(self, tokens, i, j, width):
        ordered = tokens[i].type == 'ordered_list_open'
        items, k, checkbox_list = [], i + 1, False
        indent = 16
        while k < j:
            if tokens[k].type == 'list_item_open':
                end = find_close(tokens, k)
                inner = tokens[k + 1:end]
                first_inline = next((t for t in inner if t.type == 'inline'), None)
                is_checkbox = bool(first_inline and re.match(r'\[( |x)\]\s', first_inline.content))
                checkbox_list = checkbox_list or is_checkbox
                flow = self.blocks(inner, width - indent, in_list=True)
                kwargs = {'value': '☐', 'bulletFontName': 'Sans'} if is_checkbox else {}
                items.append(ListItem(flow, **kwargs))
                k = end + 1
            else:
                k += 1
        if ordered:
            return ListFlowable(items, bulletType='1', start=int(tokens[i].attrs.get('start', 1)),
                                bulletFontName='Sans-B', bulletFontSize=9, leftIndent=indent, spaceBefore=2,
                                spaceAfter=6, bulletFormat='%s.')
        return ListFlowable(items, bulletType='bullet', start='•', bulletFontName='Sans', bulletFontSize=9,
                            leftIndent=indent, spaceBefore=2, spaceAfter=6, bulletColor=ACCENT)

    def callout(self, tokens, width):
        first = next((t for t in tokens if t.type == 'inline'), None)
        kind = 'poznámka'
        if first:
            m = re.match(r'__([^_]+?)[!:]*__', first.content)
            if m and m.group(1).lower() in CALLOUTS:
                kind = m.group(1).lower()
        border, bg = CALLOUTS[kind]
        inner = self.blocks(tokens, width - 22, in_list=False)
        # KeepTogether cannot be used inside a table cell, the callout box itself is never split
        inner = [f for item in inner for f in (item._content if isinstance(item, KeepTogether) else [item])]
        if inner and isinstance(inner[-1], Paragraph):
            inner[-1].style = ParagraphStyle('last', parent=inner[-1].style, spaceAfter=0)
        table = Table([[inner]], colWidths=[width])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor(bg)),
            ('LINEBEFORE', (0, 0), (0, -1), 3, colors.HexColor(border)),
            ('LEFTPADDING', (0, 0), (-1, -1), 10), ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 6), ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        return KeepTogether([Spacer(1, 2), table, Spacer(1, 8)])


# ---------------------------------------------------------------- document template
class Book(BaseDocTemplate):
    def __init__(self, filename, **kw):
        super().__init__(filename, pagesize=A4, leftMargin=MARGIN_L, rightMargin=MARGIN_R, topMargin=MARGIN_T,
                         bottomMargin=MARGIN_B, **kw)
        frame = Frame(MARGIN_L, MARGIN_B, AVAIL_W, PAGE_H - MARGIN_T - MARGIN_B, id='body', leftPadding=0,
                      rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([
            PageTemplate('cover', [frame], onPage=self.draw_cover),
            PageTemplate('front', [frame], onPageEnd=self.draw_front),
            PageTemplate('content', [frame], onPageEnd=self.draw_content),
        ])
        self.chapter_title = ''
        self.chapter_page = 0

    def afterFlowable(self, flowable):
        toc = getattr(flowable, 'toc', None)
        if not toc:
            return
        level, text, key = toc
        if level == 0:
            self.chapter_title = text
            self.chapter_page = self.page
        if level is not None:
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(text, key, level=level, closed=True)
            self.notify('TOCEntry', (level, escape(text), self.page, key))

    @staticmethod
    def draw_cover(canv, doc):
        canv.saveState()
        canv.setFillColor(ACCENT)
        canv.rect(0, PAGE_H - 95 * mm, PAGE_W, 95 * mm, stroke=0, fill=1)
        canv.setFillColor(colors.white)
        canv.setFont('Sans-B', 34)
        canv.drawString(MARGIN_L, PAGE_H - 52 * mm, 'Framework Vaííčko')
        canv.setFont('Sans', 13.5)
        canv.drawString(MARGIN_L, PAGE_H - 64 * mm, 'Dokumentácia MVC frameworku pre výučbu tvorby webových aplikácií')
        canv.setFont('Sans', 11)
        canv.drawString(MARGIN_L, PAGE_H - 78 * mm, f'Verzia frameworku {FW_VERSION}')
        if os.path.exists(LOGO):
            canv.drawImage(LOGO, PAGE_W / 2 - 40 * mm, PAGE_H / 2 - 60 * mm, width=80 * mm, height=80 * mm,
                           preserveAspectRatio=True, mask='auto')
        canv.setFillColor(TEXT)
        canv.setFont('Sans', 10.5)
        lines = ['Žilinská univerzita v Žiline', 'Fakulta riadenia a informatiky',
                 'Katedra softvérových technológií']
        for n, line in enumerate(lines):
            canv.drawCentredString(PAGE_W / 2, 42 * mm - n * 14, line)
        canv.setFillColor(MUTED)
        canv.setFont('Sans', 9)
        months = ['január', 'február', 'marec', 'apríl', 'máj', 'jún', 'júl', 'august', 'september', 'október',
                  'november', 'december']
        today = date.today()
        canv.drawCentredString(PAGE_W / 2, 20 * mm, f'{months[today.month - 1]} {today.year}')
        canv.restoreState()

    @staticmethod
    def footer(canv, text):
        canv.setFont('Sans', 8)
        canv.setFillColor(MUTED)
        canv.drawCentredString(PAGE_W / 2, 11 * mm, text)

    def draw_front(self, canv, doc):
        canv.saveState()
        self.footer(canv, self.roman(doc.page))
        canv.restoreState()

    def draw_content(self, canv, doc):
        canv.saveState()
        if doc.page != self.chapter_page:
            canv.setFont('Sans', 8)
            canv.setFillColor(MUTED)
            title = self.chapter_title if len(self.chapter_title) < 80 else self.chapter_title[:77] + '…'
            canv.drawString(MARGIN_L, PAGE_H - 13 * mm, title)
            canv.drawRightString(PAGE_W - MARGIN_R, PAGE_H - 13 * mm, 'Framework Vaííčko')
            canv.setStrokeColor(CODE_BORDER)
            canv.setLineWidth(0.5)
            canv.line(MARGIN_L, PAGE_H - 15 * mm, PAGE_W - MARGIN_R, PAGE_H - 15 * mm)
        self.footer(canv, str(doc.page))
        canv.restoreState()

    @staticmethod
    def roman(n):
        vals = [(10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')]
        out = ''
        for v, s in vals:
            while n >= v:
                out += s
                n -= v
        return out


# ---------------------------------------------------------------- main
def main():
    files = sorted(f for f in glob.glob(os.path.join(WIKI_DIR, '[0-9][0-9]-*.md')))
    page_names = {os.path.basename(f)[:-3] for f in files}
    md = MarkdownIt('commonmark').enable('table')
    renderer = Renderer(page_names)

    toc = TableOfContents(levelStyles=toc_styles, dotsMinLevel=0)
    story = [NextPageTemplate('front'), PageBreak(),
             Paragraph('Obsah', ParagraphStyle('toch', parent=h1, spaceAfter=12)), toc,
             NextPageTemplate('content')]
    for n, path in enumerate(files, start=1):
        name = os.path.basename(path)[:-3]
        with open(path, encoding='utf-8') as fh:
            tokens = md.parse(fh.read())
        story.append(PageBreak())
        chapter = renderer.blocks(tokens, AVAIL_W, chapter_no=(name[:2], n))
        # a trailing spacer that does not fit on a full page would create an empty page before the next chapter
        while chapter and isinstance(chapter[-1], Spacer):
            chapter.pop()
        story.extend(chapter)

    doc = Book(OUT, title='Framework Vaííčko – dokumentácia', author='Katedra softvérových technológií, FRI UNIZA',
               subject=f'Dokumentácia frameworku Vaííčko {FW_VERSION}', creator='build_book.py')
    doc.multiBuild(story)
    print('OK', OUT, doc.page, 'pages')


main()
