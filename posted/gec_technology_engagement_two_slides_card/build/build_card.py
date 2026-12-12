"""Builds the card (and the same card with boxes) from the two page images in pages/ and data/card.json.
Usage (from this folder): python3 -I -B build/build_card.py --out <folder>
Writes <folder>/card.png, <folder>/card_with_boxes.png, <folder>/elements.tsv. Exits 1 if anything does not fit its square.
Needs Python 3 with Pillow; fonts are in build/fonts/."""
import argparse, csv, hashlib, json, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True)
ap.add_argument('--config', default=os.path.join(HERE, 'data', 'card.json'))
a = ap.parse_args()
C = json.load(open(a.config, encoding='utf-8'))
os.makedirs(a.out, exist_ok=True)
N = C['size']
col = lambda k: tuple(C[k])
font = lambda b: ImageFont.truetype(os.path.join(HERE, C['fonts'][b['font']]), b['size'])
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()

# heights
def height(b):
    if b['kind'] == 'slide':
        x0, y0, x1, y1 = b['box']; return y1 - y0
    f = font(b); asc, desc = f.getmetrics(); return asc + desc

total = sum(height(b) + b['gap_after'] for b in C['blocks'])
spare = N - total
if spare < 0:
    print(f'DOES NOT FIT: the blocks need {total} px of {N}'); sys.exit(1)
top = spare // 2

def draw(boxes):
    im = Image.new('RGB', (N, N), col('background'))
    d = ImageDraw.Draw(im)
    y = top; rows = []; slide_at = {}
    for b in C['blocks']:
        h = height(b)
        if b['kind'] == 'slide':
            src = Image.open(os.path.join(HERE, b['image'])).convert('RGB')
            x0, y0, x1, y1 = b['box']; w = x1 - x0
            if w > N:
                print(f'DOES NOT FIT: slide {b["id"]} is {w} px wide'); sys.exit(1)
            x = (N - w) // 2
            im.paste(src.crop((x0, y0, x1, y1)), (x, y))
            slide_at[b['page']] = (x - x0, y - y0)
            rows.append([b['id'], b['kind'], '', '', '', x, y, x + w, y + h, f'{b["image"]} region {x0},{y0},{x1},{y1}'])
        else:
            text = b.get('text_with_boxes', b['text']) if boxes else b['text']
            f = font(b); x = C['text_left']
            l, t, r, bt = d.textbbox((x, y), text, font=f)
            if r > N - C['text_left']:
                print(f'DOES NOT FIT: {b["id"]} runs to x={r}'); sys.exit(1)
            d.text((x, y), text, font=f, fill=col(b['colour']))
            rows.append([b['id'], b['kind'], text, b['font'], b['size'], l, t, r, bt, ''])
        y += h + b['gap_after']
    if boxes:
        dx, dy = slide_at[248]
        for bx in C['boxes_on_page_248']:
            x0, y0, x1, y1 = bx['box']
            d.rectangle((x0 + dx, y0 + dy, x1 + dx, y1 + dy), outline=tuple(C['box_colours'][bx['kind']]), width=C['box_width'])
            rows.append([bx['id'], 'box_' + bx['kind'], bx['what'], '', '', x0 + dx, y0 + dy, x1 + dx, y1 + dy, f'pages/State3_Part_01_p-248.png region {x0},{y0},{x1},{y1}'])
    return im, rows

for boxes, name in ((False, 'card.png'), (True, 'card_with_boxes.png')):
    im, rows = draw(boxes)
    im.save(os.path.join(a.out, name), optimize=False)
    with open(os.path.join(a.out, name.replace('.png', '_elements.tsv')), 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(['id', 'kind', 'text', 'font', 'size_px', 'x0', 'y0', 'x1', 'y1', 'taken_from'])
        w.writerows(rows)
print(f'built: card.png and card_with_boxes.png, {N}x{N}, spare height {spare} px')
