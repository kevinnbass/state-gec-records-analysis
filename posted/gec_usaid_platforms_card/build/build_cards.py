"""build_cards.py: draws the card on USAID and the State Department's Global Engagement Center (GEC), Nov. 15 to Dec. 22, 2021: State
Department records released on Senator Rand Paul's Senate page, set in the order of the days their pages print, one line each, in the pages'
own words, each line saying whose words it is, the writer's title as the signature prints it (the names are blacked out), the file, the page
and the number printed on the page. From ../data/ alone: data/pages.tsv holds the page text.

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
body{padding:22px 30px 16px;display:flex;flex-direction:column}
.mast{font-size:13px;letter-spacing:2.2px;font-weight:700;color:#77736A;text-transform:uppercase;padding-bottom:8px;border-bottom:1.5px solid #E1DCD0}
.k{font-size:14px;letter-spacing:1.1px;text-transform:uppercase;font-weight:700;color:#4A4843;margin-top:9px;line-height:1.3}
h1{font-family:'Noto Serif',Georgia,serif;font-weight:700;letter-spacing:-0.5px;line-height:1.12;margin-top:4px;font-size:29px}
.rl{margin-top:8px;display:flex;flex-direction:column;flex:1 1 auto;justify-content:space-between;gap:5px}
.er{display:grid;grid-template-columns:96px 1fr;gap:0 12px;background:#fff;border:1.5px solid #E1DCD0;border-radius:8px;overflow:hidden}
.ed{color:#fff;font-weight:700;line-height:1.12;padding:6px 6px 6px 10px;display:flex;align-items:center}
.er.gec .ed{background:#2C5A8A}
.er.gec{border-color:#2C5A8A}
.er.usaid .ed{background:#6B675F}
.er.red{border:3px solid #B3261E}
.er.red .ed{background:#B3261E}
.eb{padding:4px 12px 5px 0}
.wh{color:#4A4843;line-height:1.25}
.wh .nm{font-weight:700;color:#141413}
.qt{font-family:'Noto Serif',Georgia,serif;line-height:1.22;margin-top:2px;color:#141413}
.qt.big{font-weight:700;line-height:1.14;margin-top:3px}
.qt.redq{color:#B3261E}
.cw{color:#2E2D2A;line-height:1.3;margin-top:2px}
.cw.lab{font-weight:700;color:#2C5A8A}
.qt .cw.lb{font-family:'Inter',system-ui,sans-serif;margin-top:0;line-height:1}
.qs{color:#6B675F;margin-top:2px;line-height:1.25}
.key{font-size:12.5px;line-height:1.32;color:#4A4843;margin-top:6px}
.key .sw{display:inline-block;width:13px;height:13px;border-radius:2px;vertical-align:-2px;margin-right:4px}
.foot{margin-top:5px;padding-top:5px;border-top:1.5px solid #E1DCD0;font-size:12.5px;line-height:1.35;color:#77736A}
'''
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
DATE_NB = r'\b(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)[a-z]*\.? (?:\d{1,2}, )?\d{4}\b'
TYPE = {'quote': '.qt', 'big': '.qt.big', 'who': '.wh', 'cardwords': '.cw', 'source': '.qs', 'date': '.ed', 'headline': 'h1', 'kicker': '.k'}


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
        return self.claim('Q:' + qid, kind='quote', value=q['text'], passage=q['lid'], document=q['file'], page=q['page'], where='lead item ' + self.L[q['lid']]['item'],
                          basis="inside the lead's quotation (data/lead_quotes.tsv) and on its page (data/pages.tsv, page text)")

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

    def cf(self, text):
        return self.claim('F:' + re.sub(r'\W+', '_', text)[:40].strip('_'), kind='fixed', value=text, basis='cards.json')

    def el(self, kind, text, claims, tag='span', cls='', whose=''):
        self.n += 1
        eid = f'c{self.card}.{kind}{self.n:02d}'
        claims = list(dict.fromkeys(claims))
        self.elements.append({'element': eid, 'card': self.card, 'kind': kind, 'text': text, 'claims': ' '.join(claims), 'waiting': '',
                              'whose_words': whose})
        t = html.escape(text)
        if kind in ('cardwords', 'kicker', 'headline', 'key'):          # in the card's own lines a date never breaks across lines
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

    def item(self, it, big=(), red=None):
        if it[0] == 'q':          # a quotation alone on its line; in large type where the row lists it under "big"
            q = self.q[it[1]]
            cls = 'qt' + (' big' if it[1] in big else '') + (' redq' if red == it[1] else '')
            return self.el('quote', '"' + q['text'] + '"', [self.cq(it[1])], 'div', cls, whose=q['whose'])
        if it[0] == 'il':          # quotations of one line, run together in page order
            parts = []
            for x in it[1]:
                q = self.q[x[1]]
                parts.append(self.el('quote', '"' + q['text'] + '"', [self.cq(x[1])], whose=q['whose']))
            return '<div class="qt">' + ' '.join(parts) + '</div>'
        if it[0] == 'lq':          # a short label of the card's own and its quotation, run on in one line
            q = self.q[it[3]]
            return ('<div class="qt">' + self.line(it[1], it[2], 'span', 'cw lb') + ' ' +
                    self.el('quote', '"' + q['text'] + '"', [self.cq(it[3])], whose=q['whose']) + '</div>')
        if it[0] == 'k':
            return self.line(it[1], it[2], 'div', 'cw' + (' lab' if it[1] in self.S.get('label_lines', []) else ''))
        raise ValueError(it)

    def span(self, doc, pages):
        ps = [str(x) for x in range(int(pages.split('-')[0]), int(pages.split('-')[1]) + 1)] if '-' in pages else [pages]
        nums = [self.pg[(doc, x)]['number_printed_on_the_page'] for x in ps]
        return f"{doc}, {'pp.' if len(ps) > 1 else 'p.'} {pages} ({' and '.join(nums)})", ps

    def source(self, srcs):
        parts, cls = [], []
        for d, p in srcs:
            t, ps = self.span(self.file(d), p)
            parts.append(t)
            cls += [self.ct(self.file(d), x) for x in ps]
        return self.el('source', ' · '.join(parts), cls, 'div', 'qs')

    def file(self, short):
        return next(f for f, _ in self.pg if f.startswith(short + '_pp'))

    def timeline(self, s):
        out = ['<div class="mast">' + self.el('mast', s['mast'][1], [self.ck(s['mast'][0], s['mast'][1])]) + '</div>']
        out.append(self.el('kicker', s['kicker'][1], [self.ck(s['kicker'][0], s['kicker'][1])], 'div', 'k'))
        out.append(self.el('headline', s['headline'][1], [self.ck(s['headline'][0], s['headline'][1])], 'h1'))
        out.append('<div class="rl">')
        for r in s['rows']:
            cls = 'er ' + r['voice'] + (' red' if r.get('red') else '')
            box = self.el('date', self.d[r['did']]['drawn'], [self.cd(r['did'])])
            out.append(f'<div class="{cls}"><div class="ed">' + box + '</div><div class="eb">')
            if r.get('who'):
                out.append(self.line(r['who'][0], r['who'][1], 'div', 'wh'))
            for it in r['items']:
                out.append(self.item(it, r.get('big', []), r.get('red')))
            out.append(self.source(r['src']) + '</div></div>')
        out.append('</div>')
        for kl in s['key']:
            sw = f'<span class="sw" style="background:{kl[2]}"></span>' if len(kl) > 2 else ''
            out.append('<div class="key">' + sw + self.el('key', kl[1], [self.ck(kl[0], kl[1])]) + '</div>')
        out.append('<div class="foot">' + self.el('foot', s['foot'], [self.cf(s['foot'])]) + '</div>')
        return ''.join(out)

    def type_css(self, s):
        return ''.join(f'{TYPE[k]}{{font-size:{v}px}}' for k, v in s.get('type_px', {}).items()) + s.get('css', '')

    def run(self):
        s = self.S
        body = self.timeline(s)
        return [f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{self.type_css(s)}</style></head><body class="timeline">{body}</body></html>\n']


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
