"""check_figure.py [--control]: checks the card and the card with boxes against the page images and the tables (CHECKS.md).
Run from this folder. Exit 0 when every check passes; with --control, exit 0 when every planted fault is reported."""
import copy, csv, hashlib, io, json, os, re, sys
from PIL import Image, ImageChops, ImageDraw
csv.field_size_limit(10**9)
H = os.path.dirname(os.path.abspath(__file__))
NAME = 'gec_technology_engagement_two_slides_card'
rd = lambda n: list(csv.DictReader(open(os.path.join(H, n), encoding='utf-8'), delimiter='\t'))

def load():
    pt = rd('data/pages.tsv')
    return {'card': Image.open(os.path.join(H, NAME + '.png')).convert('RGB'),
            'boxes': Image.open(os.path.join(H, NAME + '_with_boxes.png')).convert('RGB'),
            'pages': {int(r['page']): open(os.path.join(H, r['image_in_this_folder']), 'rb').read() for r in pt},
            'pagestab': pt, 'names': rd('data/names_on_the_two_slides.tsv'), 'counts': rd('data/counts.tsv'),
            'crops': rd('data/crops.tsv'), 'el': rd('elements.tsv'), 'elb': rd('elements_with_boxes.tsv'),
            'cfg': json.load(open(os.path.join(H, 'data', 'card.json'), encoding='utf-8'))}

img = lambda b: Image.open(io.BytesIO(b)).convert('RGB')
box = lambda e: tuple(int(e[k]) for k in ('x0', 'y0', 'x1', 'y1'))

def c1(X):
    for r in X['pagestab']:
        if hashlib.sha256(X['pages'][int(r['page'])]).hexdigest() != r['sha256_of_the_image']:
            return False, f'p. {r["page"]}: image sha256 differs from data/pages.tsv'
    return True, f'the {len(X["pagestab"])} page images have the sha256 of data/pages.tsv'

def c2(X):
    blocks = {b['id']: b for b in X['cfg']['blocks']}
    crops = {c['id']: c for c in X['crops']}
    for e in X['el']:
        if e['kind'] != 'slide': continue
        b = blocks[e['id']]; src = img(X['pages'][b['page']]).crop(tuple(b['box']))
        if hashlib.sha256(src.tobytes()).hexdigest() != crops[e['id']]['sha256_of_the_crop_pixels']:
            return False, f'{e["id"]}: the crop of the page differs from data/crops.tsv'
        if [int(v) for v in crops[e['id']]['box'].split(',')] != b['box']:
            return False, f'{e["id"]}: crop box differs between data/crops.tsv and data/card.json'
        got = X['card'].crop(box(e))
        if src.size != got.size or ImageChops.difference(src, got).getbbox():
            return False, f'{e["id"]}: the card is not the page region pixel for pixel'
    return True, 'both slides on the card are their page regions, pixel for pixel, with the crop sha256 of data/crops.tsv (2 of 2)'

def stroke_mask(X, size):
    m = Image.new('L', size, 0); d = ImageDraw.Draw(m)
    for e in X['elb']:
        if e['kind'].startswith('box_'):
            d.rectangle(box(e), outline=255, width=X['cfg']['box_width'])
    return m

def c3(X):
    a, b = X['card'], X['boxes']
    if a.size != b.size: return False, 'sizes differ'
    s2 = box([e for e in X['elb'] if e['id'] == 'S2'][0])
    keep = Image.new('L', a.size, 255); d = ImageDraw.Draw(keep)
    for e in X['elb']:
        if e['kind'].startswith('box_'):
            x0, y0, x1, y1 = box(e)
            if not (s2[0] <= x0 and x1 <= s2[2] and s2[1] <= y0 and y1 <= s2[3]):
                return False, f'{e["id"]} does not lie on the slide of p. 248'
        if e['kind'] == 'foot':
            d.rectangle((0, box(e)[1] - 2, a.width, box(e)[3] + 2), fill=0)
    strokes = stroke_mask(X, a.size)
    keep = ImageChops.subtract(keep, strokes)
    r_, g_, b_ = ImageChops.difference(a, b).split()
    diff = ImageChops.lighter(ImageChops.lighter(r_, g_), b_).point(lambda v: 255 if v else 0)
    diff = ImageChops.multiply(diff, keep)
    if diff.getbbox(): return False, f'the card with boxes differs from the card outside the box strokes at {diff.getbbox()}'
    # under the strokes, the card shows no glyph: every pixel there is dark slide ground (no channel above 110)
    under = Image.composite(a, Image.new('RGB', a.size, (0, 0, 0)), strokes)
    mx = max(ch.getextrema()[1] for ch in under.split())
    if mx > 110: return False, f'a box stroke covers a glyph (brightest pixel under the strokes {mx})'
    kinds = {e['kind'] for e in X['elb'] if e['kind'].startswith('box_')}
    cols = {k: tuple(v) for k, v in X['cfg']['box_colours'].items()}
    if len(kinds) != 2 or len(set(cols.values())) != 2: return False, 'the two kinds of boxes do not differ in colour'
    return True, f'outside its box strokes the card with boxes equals the card (foot line aside); no glyph under a stroke (brightest {mx}); two kinds of box, two colours'

def allowed(X):
    A = set()
    for n in X['names']:
        A |= {n['name_as_printed'], n['column_head_as_printed'], n['list_head_as_printed']}
    for r in X['pagestab']:
        A |= set(r['words_as_read'].split(' | ')) | set(r['markings_as_read'].split(' | '))
        A.add(r['number_printed_on_the_page'])
    A.add("TE's Four Year Strategy: Partners Supported")
    A.discard(''); return A

def c4(X):
    for n in X['names']:
        if n['read_with_certainty'] != 'yes': return False, f'{n["name_as_printed"]}: not marked read with certainty'
    for r in X['pagestab']:
        if r['text_source'] != 'read_by_eye_from_the_page_image': return False, f'p. {r["page"]}: text_source is not the reading by eye'
    A = allowed(X); n = 0
    for e in X['el'] + X['elb']:
        if e['kind'] in ('slide',) or e['kind'].startswith('box_'): continue
        t = e['text']
        if t.count('"') % 2: return False, f'{e["id"]}: odd count of quotation marks'
        for run in t.split('"')[1::2]:
            n += 1
            if run not in A: return False, f'{e["id"]}: the quoted run "{run}" stands on none of the pages read'
    return True, f'every quoted run of the card\'s strings stands among the words read by eye ({n} runs); every name read with certainty'

def c5(X):
    num = {r['page']: r['number_printed_on_the_page'] for r in X['pagestab']}
    n = 0
    for e in X['el']:
        for m in re.finditer(r'p\. (\d+) \((STATE-2025-00004-\d{7})\)', e['text']):
            n += 1
            if num.get(m.group(1)) != m.group(2): return False, f'{e["id"]}: {m.group(2)} is not the number printed on p. {m.group(1)}'
    if n != 2: return False, f'{n} page numbers found in the labels, 2 expected'
    return True, 'the numbers printed on the pages, as the labels give them, equal data/pages.tsv (2 of 2)'

def c6(X):
    N = X['names']
    def cnt(page, col=None, sub=None):
        return sum(1 for n in N if n['page'] == str(page) and (col is None or n['column_head_as_printed'] == col) and (sub is None or n['list_head_as_printed'] == sub))
    got = [cnt(247), cnt(248, 'CPD Gaming'), cnt(248, 'Tech Challenges', ''), cnt(248, 'Tech Challenges', 'Funding recipients:'),
           cnt(248, 'Synthetic Text Detector'), sum(1 for n in N if n['page'] == '248' and re.search(r'\bUSAID\b', n['name_as_printed']))]
    want = [int(c['count']) for c in X['counts']]
    if got != want: return False, f'counts recounted {got} differ from data/counts.tsv {want}'
    words = sum(1 for e in X['elb'] if e['kind'] == 'box_word'); lists = sum(1 for e in X['elb'] if e['kind'] == 'box_list')
    if (words, lists) != (got[5], 1): return False, f'{words} word boxes and {lists} list boxes; {got[5]} and 1 expected'
    return True, 'counts recounted from the names table equal data/counts.tsv: ' + ', '.join(map(str, got)) + f'; boxes: {lists} list, {words} words'

def c7(X):
    if X['card'].size != (3000, 3000) or X['boxes'].size != (3000, 3000): return False, f'sizes {X["card"].size} {X["boxes"].size}'
    return True, 'both pictures are 3000 by 3000'

CHECKS = [c1, c2, c3, c4, c5, c6, c7]

def run(X):
    out = []
    for c in CHECKS:
        try: ok, m = c(X)
        except Exception as ex: ok, m = False, f'error {ex!r}'
        out.append((c.__name__, ok, m))
    return out

def plants():
    def p1(Y):
        b = bytearray(Y['pages'][247]); b[-20] ^= 1; Y['pages'][247] = bytes(b)
    def p2(Y):
        e = [e for e in Y['el'] if e['id'] == 'S2'][0]; x, y = int(e['x0']) + 900, int(e['y0']) + 700
        r, g, b = Y['card'].getpixel((x, y)); Y['card'].putpixel((x, y), ((r + 1) % 256, g, b))
    def p3(Y):
        e = [e for e in Y['el'] if e['id'] == 'S1'][0]; x, y = int(e['x0']) + 50, int(e['y0']) + 50
        r, g, b = Y['boxes'].getpixel((x, y)); Y['boxes'].putpixel((x, y), ((r + 1) % 256, g, b))
    def p3b(Y):   # a word box moved 12 pixels onto the letter before it, and the card with boxes drawn again with it
        for e in Y['elb']:
            if e['id'] == 'B2': e['x0'] = str(int(e['x0']) - 12)
        im = Y['card'].copy(); f = [e for e in Y['elb'] if e['kind'] == 'foot']
        for e in f: im.paste(Y['boxes'].crop((0, box(e)[1] - 2, 3000, box(e)[3] + 2)), (0, box(e)[1] - 2))
        d = ImageDraw.Draw(im)
        for e in Y['elb']:
            if e['kind'].startswith('box_'):
                d.rectangle(box(e), outline=tuple(Y['cfg']['box_colours'][e['kind'][4:]]), width=Y['cfg']['box_width'])
        Y['boxes'] = im
    def p4(Y):
        Y['el'][0]['text'] += ' "Rumble"'
    def p5(Y):
        for e in Y['el']: e['text'] = e['text'].replace('STATE-2025-00004-0004006', 'STATE-2025-00004-0004007')
    def p6(Y):
        Y['names'] = [n for n in Y['names'] if n['name_as_printed'] != 'Cyabra']
    def p7(Y):
        Y['card'] = Y['card'].crop((0, 0, 3000, 2999))
    return [(1, 'one byte of p. 247 changed', p1), (2, 'one pixel of the slide on the card changed', p2),
            (3, 'one pixel changed outside the boxes', p3), (3, 'a box moved onto a glyph', p3b),
            (4, 'a quoted name on no page', p4), (5, 'a printed number one off', p5), (6, 'a name left out of the table', p6),
            (7, 'a picture one pixel short', p7)]

X = load()
if '--control' in sys.argv:
    caught = 0; P = plants()
    for i, what, p in P:
        Y = {k: (v.copy() if isinstance(v, Image.Image) else copy.deepcopy(v)) for k, v in X.items()}
        p(Y); name, ok, m = run(Y)[i - 1]
        print(f'plant ({what}) at {name}: ' + ('reported: ' + m if not ok else 'NOT REPORTED')); caught += (not ok)
    print(f'CONTROL: {caught} of {len(P)} plants reported'); sys.exit(0 if caught == len(P) else 1)
res = run(X)
for name, ok, m in res: print(('PASS ' if ok else 'FAIL ') + name + ': ' + m)
bad = sum(1 for _, ok, _ in res if not ok); print(f'{bad} failures'); sys.exit(1 if bad else 0)
