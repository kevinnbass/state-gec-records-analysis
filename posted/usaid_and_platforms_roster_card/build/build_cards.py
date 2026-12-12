"""build_cards.py: draws the roster card on USAID and the platforms in the State Department's records on the Global Engagement Center (GEC),
released on Senator Rand Paul's Senate page: twelve matters, 2021 to 2024, one dated row each, in the order of the days their pages print; each
row says who writes to whom, quotes one line in the page's own words (the row of Feb. 1, 2022 two), names the platforms on its pages and gives
the file, the pages and the numbers printed on them. From ../data/ alone: data/pages.tsv holds the page text.

  python3 -I -B build_cards.py --out OUT [--png] [--browser auto|chromium|chrome]

OUT must not exist yet. Writes OUT/card-1.html, OUT/elements.tsv (every string drawn, with the claims it rests on), OUT/claims.tsv,
OUT/BUILD.txt and, with --png, OUT/card-1.png: a square of 1000 CSS pixels at scale 3, 3000 by 3000 pixels. A card whose content is taller
than its square stops the run. The fonts are those of power_style.py. Reads only its inputs; writes only into OUT.
"""
import argparse
import csv
csv.field_size_limit(10**9)
import html
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from power_style import FONTS  # noqa: E402

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
CSS = FONTS + '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1000px;height:1000px;background:#FAF9F5;color:#141413;font-family:'Inter',system-ui,sans-serif;-webkit-font-smoothing:antialiased;text-rendering:geometricPrecision}
body{padding:18px 26px 12px;display:flex;flex-direction:column}
.mast{font-size:12px;letter-spacing:2.2px;font-weight:700;color:#77736A;text-transform:uppercase;padding-bottom:6px;border-bottom:1.5px solid #E1DCD0}
.top{display:flex;align-items:center;gap:18px;margin-top:4px}
.num{font-family:'Noto Serif',Georgia,serif;font-weight:700;letter-spacing:-3px;line-height:0.8;padding-bottom:12px}
h1{font-family:'Noto Serif',Georgia,serif;font-weight:700;letter-spacing:-0.5px;line-height:1.12}
.sub{display:grid;grid-template-columns:1fr 92px;gap:0 12px;align-items:baseline;margin-top:2px}
.k{font-weight:600;color:#4A4843;line-height:1.3}
.col{font-size:10.4px;letter-spacing:0.4px;font-weight:700;color:#4A4843;white-space:nowrap}
.rl{margin-top:5px;display:flex;flex-direction:column;flex:1 1 auto;justify-content:space-between;gap:4px}
.er{display:grid;grid-template-columns:88px 1fr 92px;gap:0 11px;background:#fff;border:1.5px solid #D6D0C2;border-radius:7px;overflow:hidden}
.ed{color:#fff;background:#3B4A5E;font-weight:700;line-height:1.15;padding:4px 4px 4px 9px;display:flex;align-items:center}
.er.red{border:3px solid #B3261E}
.er.red .ed{background:#B3261E}
.eb{padding:4px 0 4px 0}
.wh{color:#4A4843;line-height:1.24}
.wh .nm{font-weight:700;color:#141413}
.qt{font-family:'Noto Serif',Georgia,serif;line-height:1.2;margin-top:1px;color:#141413}
.qt.big{font-weight:700;line-height:1.14;margin-top:2px;margin-bottom:3px;color:#B3261E}
.er.red .wh+.qt+.wh{margin-top:5px}
.qs{color:#6B675F;margin-top:1.5px;line-height:1.2}
.pf{padding:2px 6px 2px 0;display:flex;flex-direction:column;justify-content:center;gap:0;font-weight:700;color:#141413;line-height:1.08}
.foot{margin-top:5px;padding-top:4px;border-top:1.5px solid #E1DCD0;font-size:10.8px;line-height:1.35;color:#6B675F}
'''
DATE_NB = r'\b(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)[a-z]*\.? (?:\d{1,2}, )?\d{4}\b'
TYPE = {'number': '.num', 'quote': '.qt', 'big': '.qt.big', 'who': '.wh', 'source': '.qs', 'date': '.ed', 'headline': 'h1', 'kicker': '.k', 'platform': '.pf'}


def tsv(name):
    with open(PACK / 'data' / name, newline='', encoding='utf-8') as f:          # pages.tsv: the page text is a JSON string, read as it stands
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE if name == 'pages.tsv' else csv.QUOTE_MINIMAL))


class Build:
    def __init__(self):
        self.S = json.loads((PACK / 'data' / 'cards.json').read_text(encoding='utf-8'))
        self.L = {r['lid']: r for r in tsv('lead_quotes.tsv')}
        self.pg = {(r['file'], r['page']): r for r in tsv('pages.tsv')}
        self.q = {r['qid']: r for r in tsv('quotes.tsv')}
        self.d = {r['did']: r for r in tsv('dates.tsv')}
        self.p = {r['pid']: r for r in tsv('people.tsv')}
        self.k = {r['kid']: r for r in tsv('card_words.tsv')}
        self.c = {r['cid']: r for r in tsv('platforms.tsv')}
        self.elements, self.claims = [], {}
        self.card, self.n = 1, 0

    def claim(self, cid, **kw):
        if cid not in self.claims:
            b = dict.fromkeys(['id', 'kind', 'value', 'passage', 'document', 'page', 'where', 'printed_as', 'basis'], '')
            b.update({k: str(v) for k, v in kw.items()}, id=cid)
            self.claims[cid] = b
        return cid

    def cq(self, qid):
        q = self.q[qid]
        return self.claim('Q:' + qid, kind='quote', value=q['text'], passage=q['lid'], document=q['file'], page=q['page'], where='whose words: ' + self.L[q['lid']]['whose_words_it_is'],
                          basis='the line of the roster (data/lead_quotes.tsv), whole, on its page (data/pages.tsv, page text)')

    def cd(self, did):
        d = self.d[did]
        return self.claim('D:' + did, kind=d['kind'], value=d['drawn'], document=d['file'], page=d['page'], where=d['date_line'],
                          printed_as=d['printed_on_the_page'], basis='the date line as the page prints it')

    def ct(self, doc, page):
        p = self.pg[(doc, page)]
        return self.claim(f'T:{doc}:{page}', kind='file', value=doc, document=doc, page=page, printed_as=p['number_printed_on_the_page'],
                          where=p['address_of_the_file_on_the_senate_site'], basis='data/pages.tsv: the file, the page, the number printed on the page')

    def ck(self, kid, text):
        k = self.k[kid]
        return self.claim('K:' + kid, kind='card', value=text, document=k['file'], page=k['page'], where=k['what_the_page_says'],
                          basis="the card's own words: what the page says where no checked passage carries the line")

    def cr(self, pid):
        p = self.p[pid]
        return self.claim('R:' + pid, kind='role', value=p['role'], document=p['file'], page=p['page'], where=p['where'], printed_as=p['role_as_printed'],
                          basis="the title the writer's signature prints; the name is blacked out")

    def cp(self, cid):
        c = self.c[cid]
        return self.claim('C:' + cid, kind='platform', value=c['platform'], document=c['file'], page=c['page'], where=c['where'], printed_as=c['printed_on_the_page'],
                          basis='what the page prints behind the mark (data/platforms.tsv)')

    def cf(self, text):
        return self.claim('F:' + re.sub(r'\W+', '_', text)[:40].strip('_'), kind='fixed', value=text, basis='cards.json')

    def el(self, kind, text, claims, tag='span', cls='', whose=''):
        self.n += 1
        eid = f'c{self.card}.{kind}{self.n:02d}'
        claims = list(dict.fromkeys(claims))
        self.elements.append({'element': eid, 'card': self.card, 'kind': kind, 'text': text, 'claims': ' '.join(claims), 'waiting': '',
                              'whose_words': whose})
        t = html.escape(text)
        if kind in ('cardwords', 'kicker', 'headline'):          # in the card's own lines a date never breaks across lines
            t = re.sub(DATE_NB, lambda m: m.group(0).replace(' ', '&nbsp;'), t)
        return f'<{tag}{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} data-el="{eid}">{t}</{tag}>'

    def kfull(self, parts):
        """the drawn words of one line of the card's own words: titles (r) and the card's words"""
        return ''.join(self.p[x[1]]['role'] if x[0] == 'r' else x[1] for x in parts)

    def line(self, kid, parts, tag, cls):
        """a line of the card's own words with a writer's title in it: the title its own element; the words around it cite the line"""
        full = self.kfull(parts)
        h = []
        for x in parts:
            if x[0] == 'r':
                h.append(self.el('role', self.p[x[1]]['role'], [self.cr(x[1])], cls='nm'))
            else:
                h.append(self.el('cardwords', x[1], [self.ck(kid, full)]))
        return f'<{tag} class="{cls}">' + ''.join(h) + f'</{tag}>'

    def source(self, srcs):
        parts, cls = [], []
        for d, ps, *label in srcs:          # a page named with a label (the basis of an office label) stands after the row's own pages
            f = self.file(d)
            nums = [self.pg[(f, x)]['number_printed_on_the_page'] for x in ps]
            parts.append((label[0] + ': ' if label else '') + f"{f}, {'pp.' if len(ps) > 1 else 'p.'} {', '.join(ps)} ({', '.join(nums)})")
            cls += [self.ct(f, x) for x in ps]
        return self.el('source', ' · '.join(parts), cls, 'div', 'qs')

    def file(self, short):
        return next(f for f, _ in self.pg if f.startswith(short + '_pp'))

    def roster(self, s):
        ck = lambda x: [self.ck(x[0], x[1])]
        out = ['<div class="mast">' + self.el('mast', s['mast'][1], ck(s['mast'])) + '</div><div class="top">']
        out.append(self.el('number', s['number'][1], ck(s['number']), 'div', 'num'))
        out.append(self.el('headline', s['headline'][1], ck(s['headline']), 'h1') + '</div><div class="sub">')
        out.append(self.el('kicker', s['kicker'][1], ck(s['kicker']), 'div', 'k'))
        out.append(self.el('column', s['column'][1], ck(s['column']), 'div', 'col') + '</div><div class="rl">')
        for r in s['rows']:
            out.append(f'<div class="er{" red" if r["red"] else ""}" data-row="{r["row"]}"><div class="ed">')
            out.append(self.el('date', self.d[r['did'][0]]['drawn'], [self.cd(d) for d in r['did']]) + '</div><div class="eb">')
            for ln in r['lines']:
                if ln[0] == 'w':
                    out.append(self.line(ln[1], ln[2], 'div', 'wh'))
                else:
                    q = self.q[ln[1]]
                    out.append(self.el('quote', '"' + q['text'] + '"', [self.cq(ln[1])], 'div', 'qt' + (' big' if ln[0] == 'big' else ''), whose=q['whose']))
            out.append(self.source(r['src']) + '</div><div class="pf' + (' few' if len(r['platforms']) < 4 else '') + '">')
            for c in r['platforms']:
                out.append(self.el('platform', self.c[c]['platform'], [self.cp(c)], 'div'))
            out.append('</div></div>')
        out.append('</div><div class="foot">' + self.el('foot', s['foot'], [self.cf(s['foot'])]) + '</div>')
        return ''.join(out)

    def type_css(self, s):
        return ''.join(f'{TYPE[k]}{{font-size:{v}px}}' for k, v in s.get('type_px', {}).items()) + s.get('css', '')

    def run(self):
        s = self.S
        body = self.roster(s)
        return [f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{self.type_css(s)}</style></head><body>{body}</body></html>\n']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--png', action='store_true')
    ap.add_argument('--browser', default='auto', choices=['auto', 'chromium', 'chrome'])
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f'{out} exists: give a new folder')
    b = Build()
    pages = b.run()
    out.mkdir(parents=True)
    for i, p in enumerate(pages, 1):
        (out / f'card-{i}.html').write_text(p, encoding='utf-8')
    for name, cols, rows in (('elements.tsv', ['element', 'card', 'kind', 'text', 'claims', 'waiting', 'whose_words'], b.elements),
                             ('claims.tsv', ['id', 'kind', 'value', 'passage', 'document', 'page', 'where', 'printed_as', 'basis'], list(b.claims.values()))):
        with open(out / name, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, cols, delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    lines = [f'cards {len(pages)}; elements {len(b.elements)}; claims {len(b.claims)}']
    if a.png:
        jobs = [{'html': str((out / f'card-{i}.html').resolve()), 'png': str(out / f'card-{i}.png'), 'width': 1000, 'height': 1000, 'scale': 3}
                for i in range(1, len(pages) + 1)]
        env = dict(os.environ)
        env.setdefault('TMPDIR', tempfile.mkdtemp(prefix='wc'))
        jf = Path(env['TMPDIR']) / f'jobs_{os.getpid()}.json'
        jf.write_text(json.dumps(jobs), encoding='utf-8')
        r = subprocess.run([sys.executable, '-I', '-B', str(HERE / 'capture_cards.py'), str(jf), a.browser], capture_output=True, text=True, env=env)
        if r.returncode:
            raise SystemExit('capture failed:\n' + r.stdout + r.stderr)
        res = json.loads(r.stdout.strip().splitlines()[-1])
        lines.append(f'captured with {res[0]["browser"]} {res[0]["browser_version"]}: ' + ', '.join(f'{Path(x["png"]).name} {x["px_w"]}x{x["px_h"]}' for x in res))
    (out / 'BUILD.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
