"""Draws CARD.png and three previews: the ten sites at each end of a news rater's scale, and who judged the contest it won."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, R = 3000, 3400, 90, 2910
PAPER, INK, SEC, MUTE = '#faf9f5', '#141413', '#4a4843', '#77736a'
SAFE, RISK, STATE, GRAY = '#2f7d6b', '#b8321a', '#1f3a68', '#b9b3a4'


def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


@lru_cache(None)
def font(s, w=550, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def mix(a, b, k):
    a, b = [tuple(int(c[i:i+2], 16) for i in (1, 3, 5)) for c in (a, b)]
    return tuple(round(x+(y-x)*k) for x, y in zip(a, b))


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        if size < 40:
            raise ValueError('too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')

    ends = {k: [r['site'] for r in table('the_ten_and_the_ten') if r['group in the report'].startswith(k)] for k in ('lowest', 'highest')}
    t(L, 215, 'Lowest risk: The New York Times', 220, 640, SAFE, serif=True, width=R-L)
    t(L, 440, 'Highest risk: the New York Post', 220, 640, RISK, serif=True, width=R-L)
    t(L, 556, 'of disinformation, says a news rater that won $100,000 in a State Department contest', 70, 560, width=R-L)

    # the scale
    y = 640
    for x in range(L, R):
        k = (x-L)/(R-L)
        c = mix(SAFE, '#e6c65a', k*2) if k < .5 else mix('#e6c65a', RISK, k*2-1)
        d.line((x, y, x, y+64), fill=c)
    mid, gap = (L+R)//2, 60
    for k, x0, x1, c, first, lab, al in (('lowest', L, mid-gap, SAFE, 'The New York Times', 'Its ten lowest risks', 'l'), ('highest', mid+gap, R, RISK, 'New York Post', 'Its ten highest risks', 'r')):
        t(x0 if al == 'l' else x1, y+150, lab, 68, 760, c, al)
        yy = y+184
        d.rounded_rectangle((x0, yy, x1, yy+190), 18, fill=c)
        t((x0+x1)//2, yy+128, first, 118, 760, 'white', 'm', width=x1-x0-60)
        rest = [s for s in ends[k] if s != first]
        if len(rest) != 9:
            raise ValueError('ten sites')
        yy += 214
        for i, s in enumerate(rest):
            d.rounded_rectangle((x0, yy, x1, yy+94), 14, fill=mix(c, PAPER, .84))
            t((x0+x1)//2, yy+66, s, 60, 640, c, 'm', width=x1-x0-40)
            yy += 108
    y = yy+44
    d.line((L, y, R, y), fill=INK, width=4)

    # who judged
    J = table('the_eleven_judges')
    six = [r for r in J if r['counted among the six'] == 'yes']
    t(L, y+104, 'Who judged the contest that this rater won?', 88, 780, width=R-L)
    step, top = (R-L)/len(J), y+150
    for i in range(len(J)):
        c, x = (STATE if i < len(six) else GRAY), L+step*i+step/2
        d.ellipse((x-52, top, x+52, top+104), fill=c)
        d.rounded_rectangle((x-92, top+118, x+92, top+268), 70, fill=c)
        d.rectangle((x-92, top+200, x+92, top+268), fill=c)
    t(L+8, top+352, f'{len(six)} had State Department jobs or titles', 70, 780, STATE)
    t(R, top+352, f'{len(J)-len(six)} came from elsewhere', 70, 700, SEC, 'r')
    y = top+400
    d.line((L, y, R, y), fill=INK, width=4)
    for s, c in (('The rater is the Global Disinformation Index. The contest was in 2021, the ratings of 69 American news sites are from December 2022.', SEC),
                 ('The $100,000 was for its work in East Asia and Europe, not for these ratings.', SEC),
                 ('Sources: GDI’s report, page 5. State Department files released by Senator Rand Paul, December 3, 2026: the packet for the judges.', MUTE)):
        y += 70
        t(L, y, s, 52, 480, c, width=R-L)
    return im.crop((0, 0, W, y+56))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for name, p in pictures():
        p.save(ROOT/name)
        print(name, p.size)
