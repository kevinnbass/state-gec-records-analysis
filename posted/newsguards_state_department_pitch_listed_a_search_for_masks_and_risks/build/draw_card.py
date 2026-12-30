"""Draws CARD.png and three previews: the nine searches and seven hashtags, what a match means, who can use the catalog."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, LINE, RUST, GREEN, MARK = '#faf9f5', '#141413', '#4a4843', '#6a665d', '#bdb6a6', '#b23a14', '#2f6b4a', '#ffe27a'
KX = 3  # the cut-outs are drawn three times as large as the slide on which the places below are measured (1800 wide)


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

    def para(x, y, s, size, width, w=450, c=INK, lh=1.24, serif=False):
        f, line = font(size, w, serif), ''
        for z in s.split():
            if line and d.textlength(line+' '+z, font=f) > width:
                d.text((x, y), line, fill=c, font=f, anchor='ls')
                y, line = y+size*lh, z
            else:
                line = (line+' '+z).strip()
        d.text((x, y), line, fill=c, font=f, anchor='ls')
        return y+size*lh

    def crop(name, x, y, width, x0, y0, marks):
        """a cut-out of the slide, the marked words on yellow; returns bottom and pixels per slide unit"""
        with Image.open(ROOT/'build/crops'/(name+'.png')) as c:
            c = c.convert('RGB')
        k = KX*width/c.width
        c = c.resize((width, round(c.height*width/c.width)), Image.Resampling.LANCZOS)
        on = Image.new('RGB', c.size, 'white')
        p = ImageDraw.Draw(on)
        for a, top, b, low in marks:
            p.rectangle(((a-x0)*k, (top-y0)*k, (b-x0)*k, (low-y0)*k), fill=MARK)
        c = ImageChops.multiply(c, on)
        im.paste(c, (x, int(y)))
        d.rectangle((x, int(y), x+c.width-1, int(y)+c.height-1), outline=LINE, width=4)
        return int(y)+c.height, k

    def rule(y):
        d.line((L, y, RR, y), fill=INK, width=4)

    q = {r['key']: r['the words'] for r in table('the_words')}
    S, T, X = table('the_nine_searches'), table('the_seven_hashtags'), table('the_nineteen_examples')
    need([r['number'] for r in S if r['second word'] == 'Risks'] == ['5'] and len(S) == 9, 'the nine searches')
    need([sum(r['group'] == g for r in S) for g in ('carbon dioxide or oxygen', 'a doctor', 'an everyday word')] == [7, 1, 1], 'the groups')
    need(len(T) == 7 and all(r['names carbon dioxide or oxygen'] == 'no' for r in T), 'the seven hashtags')
    need(sum(r['website'] == 'pjmedia.com' for r in X) == 1 and len(X) == 19, 'the nineteen examples')
    need('can cause hypercapnia, a condition involving too much carbon dioxide' in q['claim'], 'the claim')
    high, low = 'likely to be a false positive', 'highly likely to be a case of a site spreading the misinformation narrative directly'
    need('is '+high in q['high'] and 'is '+low in q['low'], 'what a match means')
    need('it is unlikely' in q['cdc'] and 'highly unlikely' in q['correction'] and 'which can scan every post with this tool' in q['platforms'], 'the words in the foot and in the cut-out')

    t(L, 214, 'NewsGuard’s State Department pitch listed', 206, 600, serif=True, width=RR-L)
    t(L, 412, 'a search for “Masks” AND “Risks”', 206, 600, RUST, serif=True, width=RR-L)
    y = para(L, 528, 'NewsGuard is a company. It scores news websites and keeps a catalog of claims that it calls false. In August 2022 it offered the State Department a free trial.', 80, RR-L, 540, INK)
    rule(y-46)

    y += 66
    t(L, y, '1  Nine searches and seven hashtags for one claim', 116, 760, width=RR-L)
    y = para(L, y+118, 'The claim it calls false: A mask can put too much carbon dioxide in your blood.', 86, RR-L, 560, SEC)
    marks = [(1133, 770+17.9*4-9, 1292, 770+17.9*4+9)]+[(1424, 770+17.9*i-9, e, 770+17.9*i+9) for i, e in enumerate((1561, 1500, 1527, 1567, 1534, 1543, 1516))]
    y, k = crop('searches_and_hashtags', L, y-32, RR-L, 1118, 741, marks)
    right = round(L+(1424-1118)*k)
    y += 104
    t(L, y, '7 on carbon dioxide or oxygen, 1 on a doctor.', 88, 640, SEC, width=right-L-60)
    t(L, y+118, '1 is just “Masks” and “Risks”.', 104, 780, RUST, width=right-L-60)
    t(right, y, 'None names carbon', 104, 780, RUST, width=RR-right)
    t(right, y+118, 'dioxide or oxygen.', 104, 780, RUST, width=RR-right)
    y += 184
    rule(y)

    y += 122
    t(L, y, '2  What a match means depends on NewsGuard’s score', 116, 760, width=RR-L)
    y += 130
    x2 = L+1060
    t(L, y, 'High score', 100, 780, GREEN)
    t(x2, y, 'Low score', 100, 780, RUST)
    para(L, y+126, '“'+high+'”', 112, x2-L-90, 560, INK, 1.1, serif=True)
    y = para(x2, y+126, '“'+low+'”', 112, RR-x2+10, 560, INK, 1.1, serif=True)
    d.line((x2-56, y-2*123-216, x2-56, y-90), fill=LINE, width=4)
    y -= 34
    rule(y)

    y += 122
    t(L, y, '3  Who can use the catalog, says NewsGuard', 116, 760, width=RR-L)
    y, _ = crop('who_can_use_it', L, y+44, 2060, 998, 290, [(1034, 372, 1610, 446)])
    t(L+2130, y-314, 'Government agencies', 100, 700, width=RR-L-2130)
    t(L+2130, y-196, 'and cyber defense firms', 100, 700, width=RR-L-2130)
    t(L+2130, y-78, 'are on the list, too.', 100, 700, width=RR-L-2130)
    y += 48
    rule(y)
    y = para(L, y+96, 'NewsGuard wrote these slides, not the government. No document here shows an official running these searches. The slides don’t say whether two words alone make a match. They cite the Mayo Clinic, a lung doctor and a CDC representative: “it is unlikely”. One of 19 examples, on PJ Media, quotes a doctor who makes the claim. It was later corrected.', 76, RR-L, 540, INK, 1.2)
    y = para(L, y+2, 'Sources: State Department files released by Senator Rand Paul; PJ Media. The yellow is mine.', 64, RR-L, 500, MUTE, 1.2)
    return im.crop((0, 0, W, int(y+4)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
