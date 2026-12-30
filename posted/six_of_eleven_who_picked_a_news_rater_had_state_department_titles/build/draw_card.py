"""Draws CARD.png and three previews: the eleven judges, the money and the letter, the tool, the ten sites of another report, and the e-mail of 2017."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GREEN, SAND, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2f6b4a', '#e9b79f', '#ffe27a'

def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def need(ok, what):
    if not ok:
        raise ValueError(what)


@lru_cache(None)
def font(s, w=550, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=450, c=INK, lh=1.28, serif=True, mark=''):
        """words in lines no wider than width; the words of mark stand on yellow"""
        words, f, line, lines = s.split(), font(size, w, serif), [], []
        a = b = -1
        if mark:
            m = mark.split()
            hits = [i for i in range(len(words)) if words[i:i+len(m)] == m]
            need(len(hits) == 1, 'mark: '+mark)
            a, b = hits[0], hits[0]+len(m)
        for i, z in enumerate(words):
            if line and d.textlength(' '.join(words[line[0]:i+1]), font=f) > width:
                lines.append(line)
                line = []
            line.append(i)
        for line in lines+[line]:
            on = [i for i in line if a <= i < b]
            if on:
                x1 = x+d.textlength(' '.join(words[line[0]:on[0]])+(' ' if on[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]), font=f)
                d.rectangle((x1-8, y-size*.86, x2+8, y+size*.28), fill=MARK)
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    S, J, M, N = [table(n) for n in ('the_sentences', 'the_eleven_judges', 'the_three_winners', 'the_ten_and_the_ten')]
    q = {r['key']: r['its words'] for r in S}
    six = [r for r in J if r['counted among the six'] == 'yes']
    five = [r for r in J if r['counted among the six'] == 'no']
    need((len(J), len(six), len(five)) == (11, 6, 5) and [r['chair'] for r in J] == ['chair']+['']*10, 'the eleven judges')
    money = [int(r['awarded, dollars']) for r in M]
    need(money == [100000, 100000, 50000] and M[1]['winner'] == 'Global Disinformation Index', 'the three winners')
    ten = [r['site'] for r in N if r['group in the report'].startswith('highest')]
    need(len(ten) == 10 and all(x in q['ten'] for x in ten), 'the ten')
    award = [r for r in M if r['winner'] == 'Global Disinformation Index']
    need(len(award) == 1, 'the group')
    with (ROOT/'build/crops/yellow.tsv').open(encoding='utf-8') as f:
        yellow = list(csv.DictReader(f, delimiter='\t'))

    def cut(n, x, y):
        """a cut-out of the original page with the yellow of the table laid over it"""
        y = round(y)
        with Image.open(ROOT/'build/crops'/(n+'.png')) as c:
            c = c.convert('RGB')
        o = Image.new('RGB', c.size, '#ffffff')
        g = ImageDraw.Draw(o)
        for r in yellow:
            if r['cut'] == n:
                g.rectangle([int(r[k]) for k in ('left', 'top', 'right', 'bottom')], fill=MARK)
        im.paste(ImageChops.multiply(c, o), (x, y))
        a, b = x+c.width-1, y+c.height-1
        step = [(x+int(r['left']), y+int(r['top'])) for r in yellow if r['cut'] == 'end of the '+n]
        edge = [(x, y), (a, y), (a, b), (x, b), (x, y)]
        if step:
            # the cut-out ends where the sentence ends
            u, v = step[0]
            d.rectangle((u, v, a+4, b+4), fill=PAPER)
            edge = [(x, y), (a, y), (a, v), (u, v), (u, b), (x, b), (x, y)]
        d.line(edge, fill='#8d877a', width=5, joint='curve')
        return y+c.height

    GRAY = '#8b867b'

    def rule(y):
        d.line((L, y, RR, y), fill=INK, width=4)

    t(L, 216, 'Six of eleven who picked a news rater', 214, 600, serif=True, width=RR-L)
    t(L, 430, 'had State Department titles', 214, 600, RUST, serif=True, width=RR-L)
    t(L, 540, f'The group, GDI, was awarded ${int(award[0]["awarded, dollars"]):,} in a State Department contest in 2021. It also kept a list that advertisers used.', 72, 560, SEC, width=RR-L)
    rule(584)

    # 1: the judges, the money, the letter
    y = 688
    t(L, y, '1  The eleven judges, by the packet they got', 88, 780, width=RR-L)
    XR, side, step = 2140, 92, 104
    for x, rows, col, head in ((L, six, RUST, '6 with State Department jobs or titles'), (XR, five, GRAY, '5 from elsewhere')):
        t(x, y+104, head, 82, 780, RUST if col == RUST else SEC, width=1880)
        yy = y+136
        for r in rows:
            d.rounded_rectangle((x, yy, x+side, yy+side), 16, fill=col)
            d.ellipse((x+31, yy+15, x+63, yy+47), fill='#ffffff')
            d.pieslice((x+17, yy+53, x+77, yy+113), 180, 360, fill='#ffffff')
            s = r['on the card']
            u = x+side+32
            if r['chair']:
                u += t(u, yy+71, 'THE CHAIR:', 74, 800, RUST)+20
            t(u, yy+71, s, 74, 640 if r['chair'] else 560, width=(XR-40 if x == L else RR)-u)
            yy += step
    para(XR, y+136+5*step+44, 'The center: the Global Engagement Center, the State Department’s office against foreign propaganda', 50, RR-XR, 520, SEC, 1.16, serif=False)
    y += 136+6*step+22
    t(L, y+76, 'The center sponsored the contest and had the last word on splitting the $250,000:', 74, 740, width=RR-L)
    y += 104
    x = L
    names = ['InVid/WeVerify, a tool for fact-checkers', 'GDI, the group that rates news sites', 'Two others']
    for n, v, s in zip(range(3), money, names):
        w = round((RR-L)*v/sum(money))
        d.rectangle((x, y, x+w-(12 if n < 2 else 0), y+160), fill=RUST if n == 1 else '#d8d2c4')
        c = '#ffffff' if n == 1 else INK
        t(x+30, y+74, f'${v:,}', 84, 780, c)
        t(x+30, y+140, s, 62, 620, c, width=w-70)
        x += w
    y += 160
    t(L, y+100, 'What the State Department wrote to Senator Grassley in 2023', 82, 780, width=RR-L)
    top = y+134
    low = cut('letter', L, top)
    X2 = L+2350+60
    z = para(X2, top+58, 'The letter didn’t say who the experts were.', 74, RR-X2, 740, RUST, 1.16, serif=False)
    z = para(X2, z+26, 'Their names were on the contest’s web page.', 74, RR-X2, 640, INK, 1.16, serif=False)
    z = para(X2, z+26, 'The letter named the contest, not the web page.', 74, RR-X2, 640, INK, 1.16, serif=False)
    y = max(low, z-60)+30
    rule(y)

    # 2: the tool
    y += 90
    t(L, y, '2  Its tool mostly covered English and North America', 88, 780, width=RR-L)
    top = y+36
    low = cut('application', L, top)
    z = para(L+2720, top+44, 'From its application, 2021. Veracity.ai is its tool. The award was to take it to other languages.', 54, RR-L-2720, 600, SEC, 1.15, serif=False)
    y = max(low, z-54)+30
    rule(y)

    # 3: the ten sites of the report
    y += 90
    t(L, y, '3  Another product: its 2022 report on U.S. sites', 88, 780, width=RR-L)
    t(L, y+80, 'The $100,000 was for East Asia and Europe. The report’s ten sites with the highest risk:', 66, 640, RUST, width=RR-L)
    size = 64
    while True:
        cols = [max(d.textlength(s, font=font(size, 700)) for s in ten[i::5]) for i in range(5)]
        if sum(cols)+4*50 <= RR-L:
            break
        size -= 1
    need(size >= 50, 'the ten too small')
    gap = (RR-L-sum(cols))/4
    x = L
    for i in range(5):
        for j, s in enumerate(ten[i::5]):
            t(round(x), y+170+j*82, s, size, 700)
        x += cols[i]+gap
    t(L, y+334, 'This report is not the list, but it says that advertisers use GDI’s ratings. No record I found shows that the $100,000 paid for it.', 62, 560, SEC, width=RR-L)
    y += 366
    rule(y)

    # 4: the e-mail
    y += 90
    t(L, y, '4  An e-mail of January 24, 2017, on another proposal, not on GDI', 88, 780, width=RR-L)
    top = y+36
    low = cut('email', L, top)
    z = para(L+2720, top+54, 'One person’s “personal view”, not a policy. The sender is blacked out.', 64, RR-L-2720, 660, INK, 1.16, serif=False)
    need(z-60 < low, 'the words beside the e-mail')
    y = low+30
    rule(y)
    y += 4
    for s, col, z in (('The panel is as the packet planned it; I found no score sheet. The letter gave the sum and said that the work was abroad.', INK, 56),
                      ('Sources: State Department files released by Senator Rand Paul on December 3, 2026; the letter; GDI’s report on 69 sites; the contest’s web page. Told in part before by the Washington Examiner and a House committee’s staff. The yellow is mine.', SEC, 50)):
        y = para(L, y+z*1.14, s, z, RR-L, 560 if col == INK else 500, col, lh=1.16, serif=False)-z*1.16+12
    return im.crop((0, 0, W, int(y+36)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
