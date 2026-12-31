"""Check the tables, the page, the limits and all image pixels."""
import argparse, hashlib, re, sys
from pathlib import Path
from PIL import Image, ImageChops
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent


def need(ok, what):
    if not ok:
        raise ValueError(what)


def check():
    K, J = draw_card.table('the_ten_and_the_ten'), draw_card.table('the_eleven_judges')
    lo, hi = [[r['site'] for r in K if r['group in the report'].startswith(k)] for k in ('lowest', 'highest')]
    need(len(lo) == len(hi) == 10 and 'The New York Times' in lo and 'New York Post' in hi, 'ten and ten')
    need(len(J) == 11 and sum(r['counted among the six'] == 'yes' for r in J) == 6, 'the judges')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# Lowest risk: The New York Times. Highest risk: the New York Post.\n') and len(alt) < 1000, 'headline or ALT')
    need(all(f'| {a} | {b} |' in page for a, b in zip(lo, hi)), 'the ten and the ten on the page')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, k = line.split('  ', 1)
        need(hashlib.sha256((ROOT/k).read_bytes()).hexdigest() == a, k)
    print('Ten and ten, six of eleven. Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.parse_args()
    try:
        check()
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL: '+str(exc))
