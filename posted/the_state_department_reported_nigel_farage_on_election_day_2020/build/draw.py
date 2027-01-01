#!/usr/bin/env python3
"""Draws CARD.png and CARD_2.png from sources/quotations.tsv and the two cuts of the released pages in build/art/ (Python 3 and Pillow)."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from count import ROOT, words
from PIL import Image, ImageDraw, ImageFont
PAPER, INK, INK2, MUTE, LINE, ACC, ACCT, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#f6cdb8'
W, L, R = 3000, 135, 2865
def font(kind, size, wt=400):
    f = ImageFont.truetype(os.path.join(ROOT, 'build', 'fonts', ('newsreader' if kind == 'n' else 'inter') + '.woff2'), size); f.set_variation_by_axes([wt, 60] if kind == 'n' else [28, wt]); return f
class Card:
    def __init__(s): s.i = Image.new('RGB', (W, 3750), PAPER); s.d = ImageDraw.Draw(s.i)
    def t(s, x, y, txt, size, col=INK, wt=400, k='i'):
        f = font(k, size, wt); s.d.text((x, y), txt, font=f, fill=col); b = s.d.textbbox((x, y), txt, font=f); assert b[0] >= 40 and b[2] <= W - 40 and b[3] <= 3750, ('runs out', txt, b)
    def head(s, kick, title, top=232):
        s.t(L, 85, kick.upper(), 72, MUTE, 600); s.d.rectangle([L, 185, R, 188], fill=LINE); y = 225; z = top
        while max(s.d.textlength(l, font=font('n', z, 650)) for l in title) > R - L: z -= 2
        for l in title: s.t(L, y, l, z, INK, 650, 'n'); y += int(z * 1.02)
        return y + 55
    def art(s, y, name, box=None, pad=36):
        """a cut of the released page, enlarged, in a thin frame"""
        a = Image.open(f'{ROOT}/build/art/{name}').convert('RGB'); a = a.crop(box) if box else a; w = R - L - 2 * pad; a = a.resize((w, round(a.height * w / a.width)), Image.LANCZOS)
        s.d.rectangle([L, y, R, y + a.height + 2 * pad], fill='#ffffff', outline=MUTE, width=4); s.i.paste(a, (L + pad, y + pad)); return y + a.height + 2 * pad + 60
    def marked(s, y, text, marks, size, x0=L, x1=R):
        on = [False] * len(text)
        for m in marks: a = text.index(m); on[a:a + len(m)] = [True] * len(m)
        f = font('n', size, 500); g = font('n', size, 700); sp = s.d.textlength(' ', font=f); lines = [[]]; x = x0; p = 0
        for w in text.split(' '):
            hot = on[p + 1 if w[0] == '"' and len(w) > 1 else p]; p += len(w) + 1; n = s.d.textlength(w, font=g if hot else f)
            if x + n > x1: lines.append([]); x = x0
            lines[-1].append((x, w, n, hot)); x += n + sp
        for l in lines:
            for j, (x, w, n, hot) in enumerate(l):
                if hot: s.d.rectangle([x - 8, y - size * .02, x + n + (sp + 1 if j + 1 < len(l) and l[j + 1][3] else 8), y + size * 1.08], fill=MARK)
            for x, w, n, hot in l: s.d.text((x, y), w, font=g if hot else f, fill=ACCT if hot else INK)
            y += int(size * 1.3)
        return y
    def said(s, y, text, marks, size):
        top = y; y = s.marked(y, text, marks, size, L + 75); s.d.rectangle([L, top, L + 16, y - 20], fill=ACC); return y + 45
    def foot(s, y, src):
        s.d.rectangle([L, y, R, y + 3], fill=LINE); y += 30
        for l in src: s.t(L, y, l, 70, MUTE); y += 84
        s.i = s.i.crop((0, 0, W, y + 30))
    def save(s, n): assert s.i.height <= 1.25 * W, s.i.height; s.i.save(f'{ROOT}/{n}', optimize=True); print(n, s.i.size)
def card1():
    c = Card(); y = c.head('Election Day, November 3, 2020', ['A State Department', 'contractor reported Nigel', 'Farage on Election Day'])
    c.t(L, y, 'The report, as the State Department has it on file:', 92, INK2); y = c.art(y + 145, 'farage_report_title.png')
    c.t(L, y, 'The reason it gives:', 92, INK2); why = words('The Farage report, 12:00 PM: the reason'); why = why[why.index('It misrepresents'):]
    y = c.said(y + 150, '"' + why + '"', ['misrepresents BLM movement', 'could incite people'], 138)
    c.foot(y, ['Filed with a Stanford-led election project. The file does not say what became of it.', 'Source: State Department records released by Sen. Rand Paul, December 2026.']); c.save('CARD.png')
def card2():
    c = Card(); y = c.head('Election Day, November 3, 2020, 12:27 AM', ['"I am unable to investigate"', 'was part of the report'])
    c.t(L, y, 'A State Department contractor on a tweet from Aubrey Huff,', 92, INK2); c.t(L, y + 112, 'who won the World Series twice:', 92, INK2); y = c.art(y + 260, 'huff_report.png', (0, 0, 825, 85))
    q = words('The Huff report, 12:27 AM'); y = c.said(y + 10, '"' + q[q.index('Due to'):] + '"', ['Privacy Act restrictions', 'unable to investigate'], 190)
    c.t(L, y, 'Right under it is the link to the tweet.', 92, INK2, 600); y += 170
    c.foot(y, ['The record notes: "Deemed duplicate by EIP and resolved as deleted".', 'It does not say whether the report or the tweet.', 'Sources: State Department records (Sen. Rand Paul), House Judiciary Committee.']); c.save('CARD_2.png')
card1(); card2()
