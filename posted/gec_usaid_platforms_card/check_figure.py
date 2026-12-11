"""check_figure.py: checks every element of the card against its claims, the lead's quotations and the page text. Python only; reads only
files beside it (elements.tsv, claims.tsv, REPRODUCE.md, data/).

  python3 -I -B check_figure.py [--control]

One line per rule; the run ends "CHECK PASS <n> elements" or "CHECK FAIL". The rules:
  V    every claim an element cites is in claims.tsv; every element cites one
  Q1   every quotation stands word for word inside the lead quotation it names (data/lead_quotes.tsv), after folding (typographic quotation
       marks and dashes made plain, white space collapsed), on that quotation's file and page
  Q2   and in the text of that page (data/pages.tsv, the page text)
  Q3   a quotation has at most 25 words
  Q4   every run in quotation marks in any element lies inside a quotation claim that element cites
  W    the quotations of each lead quotation drawn, in page order, give it whole, but for the words data/drawn_in_part.tsv names
  CEN  the centre of the card: the USAID line of Dec. 22, 2021, "questions about how we elevate content moderation issues related to
       mis/dis/mal-information (MDM) to global technology platforms like Facebook, Twitter and YouTube.", whole, in large type, the one red element
  CAU  the card is its dated lines and nothing beside them: every row has a date; what the pages do not show, the hold of Dec. 22, 2021 (the
       reply "Yes, let's hold off for now.") and the GEC's own limit ("related only to GEC Mission set ...") are not drawn, and the key
       names the colours of the dated lines only
  LIM  they stand in REPRODUCE.md, Limits: the hold, with the GEC's two sentences and USAID's reply word for word as p. 319 prints them
       (data/pages.tsv) and that page named; that the hold is not the end of the thread; what no page of the thread shows, always said of
       the thread ("No page shows" alone is refused); the Nov. 15 e-mail as the GEC's, and that no page says it and the thread are one matter
  K    whose words: every quotation's whose_words is the column whose of its lead quotation (gec, usaid, thread)
  X    the card's own words (every element but quotations) never say that USAID asked a platform to take anything down or remove anything,
       that USAID pressed or flagged anything, that the meeting took place, that the Ethiopia message, the plan and the December thread are one
       matter, or that one thing followed from another (because, led to, in response, as a result, prompted)
  NAME no name is drawn: no element of kind name; no blacked-out name guessed; the names the pages print in a header or a greeting (the Cc
       line of p. 317, "Diana") are not drawn; the foot says once that the names are blacked out
  SRC  the source names the State Department records released on Senator Rand Paul's Senate page and never "the USAID Files"
  P177 the line of the USAID Files of Nov. 12, 2021 (an introduction of Meta to USAID by the National Security Council) is not drawn
  LET  no gloss of letters the pages do not spell out (AF, SBU, MDM, IDTT, OTI, DRG, ITR, PSE); GEC only as "Global Engagement Center"
  ORG  no organization or person is named in the card's own words: every capitalised word in them is a word of the lexicon below
  NUM  no number in the card's own words but the days of the date lines and the year 2021
  PR   no pronoun for any person outside quotation marks
  U    no row id and no folder name (words joined by an underscore) is drawn, but the files' own names on a source line
  T    every file named on a source line is a file of data/pages.tsv, with the page and the number printed on that page
  S    each line's source line names the file and a page span holding every quotation's page, every title's page and its date's page
  D    every date's line stands on its page; the day it prints is the day drawn; the lines run in order of their days
  N    every writer's title stands on the page its claim gives, as printed; the element draws it as the claim gives it
  KW   every line in the card's own words cites a card-words claim whose value is the line as drawn and is that line in data/card_words.tsv
  RED  one red element on the card, the centre
--control plants faults in memory, one at a time; each must be reported by its own rule; it ends "CONTROL PASS: n of n changes reported".
"""
import argparse
import copy
import csv
import json
import re
import sys
from pathlib import Path

csv.field_size_limit(10**9)
HERE = Path(__file__).resolve().parent
PRON = r'\b(he|she|him|her|his|hers|himself|herself|they|them|their)\b'
MONTHS = 'January February March April May June July August September October November December'.split()
RULES = ('V', 'Q1', 'Q2', 'Q3', 'Q4', 'W', 'CEN', 'CAU', 'LIM', 'K', 'X', 'NAME', 'SRC', 'P177', 'LET', 'ORG', 'NUM', 'PR', 'U', 'T', 'S', 'D', 'N', 'KW', 'RED')
CENTRE = ('questions about how we elevate content moderation issues related to mis/dis/mal-information (MDM) to global technology platforms like '
          'Facebook, Twitter and YouTube.')
LIMIT = 'I help lead GEC engagements with the tech sector related only to GEC Mission set (disinformation and propaganda).'
HOLD = "Yes, let's hold off for now."
HELD = ('I am departing the State Department on 1/7 to return to the private sector.',
        "Citing that, I'd suggest we hold unless you'd prefer to speak to my replacement on the dates proposed below?", HOLD)
SAID = ('The meeting was put on hold on Dec. 22, 2021.', 'The hold is not the end of the thread.',
        'No page of the thread shows that a meeting took place, that USAID raised anything with a platform',
        "The message of Nov. 15, 2021 is the GEC's", 'No page says the Ethiopia message, the plan and the December thread are one matter.')
X_PAT = re.compile(r"(USAID|it|the agency|the adviser|the writer) (asked|told|urged|pressed|flagged|got)\b|\b(take|took|taken) (it |them |anything |content )?down\b|"
                   r"\bremov(e|ed|al)\b|\bpress(ed|ing)?\b|\bflag(s|ged|ging)?\b|took place|was held|\bmet with\b|"
                   r"one matter|the same matter|because|led to|in response|as a result|prompted|so that|therefore|after which", re.I)
NAMES = re.compile(r"Stewart|Samaruddin|Diana|Devermont|Zafar|Thomas-Jensen|Frisbie|Zakem", re.I)
P177 = re.compile(r"Devermont|Zafar|Thomas-Jensen|National Security Council|\bNSC\b|Nov\. 12|Re: Introduction|walk you through our concerns", re.I)
GLOSS = re.compile(r"Bureau of African|African Affairs|Sensitive But|mis-?/?dis|Information Domain Task Team \(|\(IDTT\)|Office of Transition|"
                   r"Democracy, Human Rights|Innovation|Private Sector Engagement|\bGEC \(|Global Engagement Center \((?!GEC)", re.I)
LEXICON = set('''State Department State's USAID USAID's GEC GEC's Global Engagement Center AF Facebook Twitter YouTube Nov Dec Jan On A The
NOV DEC TO USAID THE STATE DEPARTMENT'S GLOBAL ENGAGEMENT CENTER GEC AND PLATFORMS RECORDS Two Blue Grey Information Domain
Task Team Source Senator Rand Paul's Senate Some December Ethiopia Senior Advisor From'''.split())
OWN_KINDS = ('cardwords', 'kicker', 'headline', 'key', 'foot', 'mast')


def tsv(p, raw=False):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE if raw else csv.QUOTE_MINIMAL))


def fold(t):
    for a, b in (('‘', "'"), ('’', "'"), ('“', '"'), ('”', '"'), ('–', '-'), ('—', '-'), ('​', ''), ('\xa0', ' '), ('﻿', '')):
        t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t).strip()


def nosp(t):
    return re.sub(r'\s+', '', fold(t))


def day(t):
    m = re.search(r'\b(\d{1,2}) ([A-Za-z]{3})[a-z]* (\d{4})\b', t or '')
    if m:
        mm = [i for i, n in enumerate(MONTHS, 1) if n.lower().startswith(m[2].lower())]
        return (int(m[3]), mm[0], int(m[1])) if mm else None
    m = re.search(r'\b([A-Za-z]{3})[A-Za-z]*\.? (\d{1,2}),? (\d{4})', t or '')
    mm = [i for i, n in enumerate(MONTHS, 1) if m and n.lower().startswith(m[1].lower())]
    return (int(m[3]), mm[0], int(m[2])) if mm else None


def pages_of(t):
    m = re.fullmatch(r'(\d+)-(\d+)', t.strip())
    return set(range(int(m[1]), int(m[2]) + 1)) if m else {int(x) for x in re.findall(r'\d+', t)}


def unquoted(t):
    return re.sub(r'"[^"]*"', ' ', t)


class State:
    def __init__(self):
        self.el = tsv(HERE / 'elements.tsv')
        self.cl = {c['id']: c for c in tsv(HERE / 'claims.tsv')}
        self.L = {r['lid']: r for r in tsv(HERE / 'data' / 'lead_quotes.tsv')}
        self.q = {r['qid']: r for r in tsv(HERE / 'data' / 'quotes.tsv')}
        self.d = {r['did']: r for r in tsv(HERE / 'data' / 'dates.tsv')}
        self.p = {r['pid']: r for r in tsv(HERE / 'data' / 'people.tsv')}
        self.k = {r['kid']: r for r in tsv(HERE / 'data' / 'card_words.tsv')}
        self.part = {r['lead_quote']: r for r in tsv(HERE / 'data' / 'drawn_in_part.tsv')}
        self.spec = json.loads((HERE / 'data' / 'cards.json').read_text(encoding='utf-8'))
        self.pg = {(r['file'], r['page']): r for r in tsv(HERE / 'data' / 'pages.tsv', raw=True)}
        m = re.search(r'^## Limits\n(.*?)^## ', (HERE / 'REPRODUCE.md').read_text(encoding='utf-8'), re.S | re.M)
        self.limits = fold(m[1]) if m else ''
        self.pages = {k: json.loads(v['page_text_as_json_string']) for k, v in self.pg.items()}


def check(s):
    bad = {r: [] for r in RULES}
    cl, E = s.cl, s.el
    for e in E:
        ids = e['claims'].split()
        if not ids:
            bad['V'].append(f"{e['element']}: cites no claim")
        for c in ids:
            if c not in cl:
                bad['V'].append(f"{e['element']}: cites {c}, not in claims.tsv")
    quotes = [e for e in E if e['kind'] == 'quote']
    for e in quotes:
        qc = [cl[c] for c in e['claims'].split() if c in cl and cl[c]['kind'] == 'quote']
        if not qc:
            bad['Q1'].append(f"{e['element']}: a quotation that cites no quotation claim")
            continue
        c = qc[0]
        L = s.L.get(c['passage'])
        v = fold(c['value'])
        if fold(e['text']) != '"' + v + '"':
            bad['Q1'].append(f"{e['element']}: drawn text is not its claim's words")
        if L is None or v not in fold(L['words_as_the_lead_prints_them']) or L['file'] != c['document'] or L['page'] != str(c['page']):
            bad['Q1'].append(f"{e['element']}: not inside lead quotation {c['passage']} on {c['document']} p. {c['page']}")
        if nosp(c['value']) not in nosp(s.pages.get((c['document'], str(c['page'])), '')):
            bad['Q2'].append(f"{e['element']}: not on {c['document']} p. {c['page']}")
        if len(c['value'].split()) > 25:
            bad['Q3'].append(f"{e['element']}: {len(c['value'].split())} words")
        if L is not None and e['whose_words'] != L['whose']:
            bad['K'].append(f"{e['element']}: whose_words {e['whose_words']!r}, the lead quotation's {L['whose']!r}")
    for e in E:
        qv = [fold(cl[c]['value']) for c in e['claims'].split() if c in cl and cl[c]['kind'] == 'quote']
        for run in re.findall(r'"([^"]+)"', fold(e['text'])):
            if not any(run in v for v in qv):
                bad['Q4'].append(f"{e['element']}: quoted run in no quotation claim it cites: {run[:60]!r}")
    by = {}
    for e in quotes:
        for c in e['claims'].split():
            if c in cl and cl[c]['kind'] == 'quote':
                by.setdefault(cl[c]['passage'], []).append(cl[c]['value'])
    for u, vs in by.items():
        whole = fold(s.L[u]['words_as_the_lead_prints_them']) if u in s.L else ''
        pcs = sorted(vs + [x for x in s.part.get(u, {}).get('left_out', '').split(' || ') if x], key=lambda x: whole.find(fold(x)))
        at, ok = 0, True
        for x in pcs:
            i = whole.find(fold(x), at)
            if i < 0 or whole[at:i].strip():
                ok = False
                break
            at = i + len(fold(x))
        if not ok or whole[at:].strip():
            bad['W'].append(f'lead quotation {u}: the quotations drawn (with the words left out in the open) do not give it whole, in page order')
    for u in s.L:
        if u not in by:
            bad['W'].append(f'lead quotation {u}: in data/lead_quotes.tsv but not drawn')
    # CEN, RED
    cen = [e for e in quotes if fold(e['text']) == '"' + CENTRE + '"']
    reds = [r for r in s.spec['rows'] if r.get('red')]
    if len(cen) != 1:
        bad['CEN'].append('the centre is not drawn whole, once')
    else:
        r = next((r for r in s.spec['rows'] if r.get('red')), {})
        if r.get('did') != 'd1222a' or r.get('red') not in r.get('big', []) or s.q.get(r.get('red'), {}).get('text') != CENTRE or 'Q:' + r.get('red', '') not in cen[0]['claims'].split():
            bad['CEN'].append('the centre is not the large red line of Dec. 22, 2021')
    if len(reds) != 1:
        bad['RED'].append(f'{len(reds)} red lines: one red element, the centre, is the rule')
    own = [e for e in E if e['kind'] in OWN_KINDS]
    # CAU
    if [r for r in s.spec['rows'] if not r.get('did')] or any(e['kind'] == 'undate' for e in E) or len(s.spec['rows']) != len([e for e in E if e['kind'] == 'date']):
        bad['CAU'].append('a row without a date')
    for e in E:
        t = fold(e['text'])
        if re.search(r'on the same pages|what cuts against', t, re.I):
            bad['CAU'].append(f"{e['element']}: a label beside the dated lines")
        if re.search(r'hold off|suggested holding|put on hold|\bwe hold\b', t, re.I):
            bad['CAU'].append(f"{e['element']}: the hold of Dec. 22, 2021 is drawn")
        if re.search(r'\bno page\b', t, re.I):
            bad['CAU'].append(f"{e['element']}: what no page shows is drawn")
        if 'GEC Mission set' in t or t.strip('"') in fold(LIMIT) and len(t.split()) > 4:
            bad['CAU'].append(f"{e['element']}: the GEC's own limit is drawn")
        if e['kind'] == 'key' and set(re.findall(r'\b(blue|grey|red|green|black)\b', t.lower())) != {'blue', 'grey', 'red'}:
            bad['CAU'].append(f"{e['element']}: the key names another colour than those of the dated lines")
    # LIM
    p319 = next((v for k, v in s.pages.items() if k[0].startswith('State2_Part_15') and k[1] == '319'), '')
    at = s.limits.find('The meeting was put on hold')
    bullet = s.limits[at:s.limits.find(' - ', at)] if at >= 0 else ''
    for w in HELD:
        if '"' + w + '"' not in bullet or nosp(w) not in nosp(p319):
            bad['LIM'].append(f'not in the sentences on the hold, or not on p. 319: {w[:50]!r}')
    if '(State2_Part_15, p. 319)' not in bullet:
        bad['LIM'].append('the sentences on the hold do not name p. 319')
    for w in SAID:
        if w not in s.limits:
            bad['LIM'].append(f'Limits does not say: {w[:70]!r}')
    if re.search(r'No page shows', s.limits):
        bad['LIM'].append('"No page shows" without "of the thread"')
    # X
    for e in own:
        t = unquoted(e['text'])
        if X_PAT.search(t):
            bad['X'].append(f"{e['element']}: {X_PAT.search(t).group(0)!r} in the card's own words")
        g = GLOSS.search(t)
        if g:
            bad['LET'].append(f"{e['element']}: {g.group(0)!r}: a gloss the pages do not print")
        for w in re.findall(r"\b[A-Z][\w'-]*", t):
            if w not in LEXICON and w.rstrip("'s") not in LEXICON:
                bad['ORG'].append(f"{e['element']}: {w!r} is no word of the lexicon (an organization or person named?)")
        tt = re.sub(r'\b(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)[a-z]*\.? \d{1,2}(, 2021)?\b', ' ', t)
        tt = re.sub(r'\b2021\b', ' ', tt)
        if re.search(r'\d', tt):
            bad['NUM'].append(f"{e['element']}: a number in the card's own words: {tt.strip()[:60]!r}")
    # NAME, SRC, P177
    for e in E:
        if e['kind'] == 'name':
            bad['NAME'].append(f"{e['element']}: a name drawn")
        if NAMES.search(e['text']):
            bad['NAME'].append(f"{e['element']}: {NAMES.search(e['text']).group(0)!r}: a name drawn")
        if re.search(r'USAID Files', e['text'], re.I):
            bad['SRC'].append(f"{e['element']}: names the USAID Files")
        if P177.search(e['text']):
            bad['P177'].append(f"{e['element']}: {P177.search(e['text']).group(0)!r}: the line of the USAID Files of Nov. 12, 2021")
    for p_ in s.p.values():
        if p_['name']:
            bad['NAME'].append(f"people.tsv gives {p_['pid']} a name")
    foot = [e for e in E if e['kind'] == 'foot']
    if len(foot) != 1 or "State Department records on the Global Engagement Center, released on Senator Rand Paul's Senate page" not in foot[0]['text']:
        bad['SRC'].append('the foot does not name the State Department records released on the Senate page')
    if sum(len(re.findall(r'names are blacked out', e['text'])) for e in E) != 1 or not (foot and 'names are blacked out' in foot[0]['text']):
        bad['NAME'].append('the card does not say once, in the foot, that the names are blacked out')
    for e in E:
        if e['kind'] != 'quote' and re.search(PRON, unquoted(e['text']), re.I):
            bad['PR'].append(f"{e['element']}: a pronoun outside quotation marks")
        t = e['text']
        if e['kind'] == 'source':
            for f_ in {k[0] for k in s.pg}:
                t = t.replace(f_, '')
        if re.search(r'\b[A-Z]-\d{3,4}\b|\w+_\w+', t):
            bad['U'].append(f"{e['element']}: a row id or folder name drawn")
    # T, S
    rows, cur = [], None
    for e in E:
        if e['kind'] == 'date':
            cur = [e]
            rows.append(cur)
        elif cur is not None:
            cur.append(e)
            if e['kind'] == 'source':
                cur = None
    for e in E:
        if e['kind'] != 'source':
            continue
        for c in e['claims'].split():
            c_ = cl.get(c, {})
            if c.startswith('T:'):
                pg = s.pg.get((c_.get('document'), str(c_.get('page'))))
                if not pg or pg['number_printed_on_the_page'] != c_.get('printed_as') or c_['value'] not in e['text'] or c_['printed_as'] not in e['text']:
                    bad['T'].append(f"{e['element']}: {c_.get('value')} p. {c_.get('page')} is not a page of data/pages.tsv with its printed number, drawn")
    for r in rows:
        src = [e for e in r if e['kind'] == 'source']
        if not src:
            bad['S'].append(f"{r[0]['element']}: a line without a source line")
            continue
        spans = {}
        for part in src[0]['text'].split(' · '):
            m = re.match(r'(\S+\.pdf), pp?\. ([\d-]+) \(', part)
            if not m:
                bad['S'].append(f"{src[0]['element']}: {part!r} is not a file and pages")
                continue
            spans.setdefault(m[1], set()).update(pages_of(m[2]))
        for e in r:
            for c in e['claims'].split():
                c_ = cl.get(c, {})
                if c_.get('kind') in ('quote', 'role', 'date') and c_.get('page'):
                    if int(c_['page']) not in spans.get(c_['document'], set()):
                        bad['S'].append(f"{src[0]['element']}: does not name {c_['document']} p. {c_['page']} ({c})")
    # D
    last = None
    for e in E:
        if e['kind'] != 'date':
            continue
        for c in e['claims'].split():
            c_ = cl.get(c)
            if not c_ or c_['kind'] != 'date':
                continue
            if e['text'] != c_['value']:
                bad['D'].append(f"{e['element']}: draws {e['text']!r}, the claim {c_['value']!r}")
            if nosp(c_['where']) not in nosp(s.pages.get((c_['document'], str(c_['page'])), '')) or fold(c_['printed_as']) not in fold(c_['where']):
                bad['D'].append(f"{e['element']}: date line not on {c_['document']} p. {c_['page']}")
            if day(c_['printed_as']) != day(c_['value']) or day(e['text']) != day(c_['value']):
                bad['D'].append(f"{e['element']}: the page prints {c_['printed_as']!r}, drawn {e['text']!r}")
            if last and day(e['text']) and day(e['text']) < last:
                bad['D'].append(f"{e['element']}: out of order")
            last = day(e['text']) or last
    # N
    for e in E:
        for c in e['claims'].split():
            c_ = cl.get(c)
            if c_ and c_['kind'] == 'role':
                if nosp(c_['printed_as']) not in nosp(s.pages.get((c_['document'], str(c_['page'])), '')) or c_['value'] != c_['printed_as']:
                    bad['N'].append(f"{e['element']}: title {c_['value']!r} not as printed on {c_['document']} p. {c_['page']}")
                if e['kind'] == 'role' and e['text'] != c_['value']:
                    bad['N'].append(f"{e['element']}: draws {e['text']!r}, the title {c_['value']!r}")
    # KW
    lines = {}
    for e in E:
        ks = [c for c in e['claims'].split() if c.startswith('K:')]
        if e['kind'] in OWN_KINDS and e['kind'] != 'foot' and not ks:
            bad['KW'].append(f"{e['element']}: a line of the card's own words without a card-words claim")
        for c in ks:
            if c in cl:
                if cl[c]['value'] != s.k.get(c[2:], {}).get('drawn'):
                    bad['KW'].append(f"{c}: claim value is not the line's drawn words in data/card_words.tsv")
                lines.setdefault(c, set())
    for c in lines:
        idx = [i for i, e in enumerate(E) if c in e['claims'].split()]
        a, b = idx[0], idx[-1]
        while a > 0 and E[a - 1]['kind'] == 'role':
            a -= 1
        while b + 1 < len(E) and E[b + 1]['kind'] == 'role':
            b += 1
        drawn = ''.join(e['text'] for e in E[a:b + 1])
        if c in cl and drawn != cl[c]['value']:
            bad['KW'].append(f"{c}: the line as drawn {drawn[:70]!r} is not its claim {cl[c]['value'][:70]!r}")
        kd = s.k.get(c[2:], {}).get('drawn', '')
        if c in cl and kd and kd not in cl[c]['value']:
            bad['KW'].append(f"{c}: data/card_words.tsv's line {kd[:50]!r} is not in the line as drawn")
    return bad


def plants(s0):
    P = []

    def el(s, kind, has=''):
        return next(e for e in s.el if e['kind'] == kind and has in e['text'])

    def p_word(s):
        e = el(s, 'quote', 'regular ongoing'); e['text'] = e['text'].replace('regular ongoing', 'regular weekly')
        c = s.cl['Q:eng']; c['value'] = c['value'].replace('regular ongoing', 'regular weekly')
    P.append(('Q1', 'a changed word in a quotation', p_word))

    def p_date(s):
        el(s, 'date', 'Nov. 15').__setitem__('text', 'Nov. 16, 2021')
    P.append(('D', 'a wrong date', p_date))

    def p_date_claim(s):
        s.cl['D:d1222a']['value'] = 'Dec. 21, 2021'; el(s, 'date', 'Dec. 22').__setitem__('text', 'Dec. 21, 2021')
    P.append(('D', 'a wrong date in the claim and the drawing alike', p_date_claim))

    def p_page(s):
        s.cl['Q:elev']['page'] = '319'
    P.append(('Q1', 'a wrong page for a quotation', p_page))

    def p_page_src(s):
        e = el(s, 'source', 'p. 321 (STATE-2025-00004-0003633)')
        e['text'] = e['text'].replace('p. 321 (STATE-2025-00004-0003633)', 'p. 320 (STATE-2025-00004-0003633)', 1)
    P.append(('S', 'a wrong page on a source line', p_page_src))

    def p_printed(s):
        e = el(s, 'source', '0003634'); e['text'] = e['text'].replace('0003634', '0003635')
    P.append(('T', 'a wrong number printed on the page', p_printed))

    def p_takedown(s):
        e = el(s, 'cardwords', 'the writer was connected'); e['text'] = e['text'].replace('the writer was connected to two people', 'USAID asked Facebook to take content down')
    P.append(('X', '"USAID asked a platform to take down" in the card\'s own words', p_takedown))

    def p_asked(s):
        e = el(s, 'headline'); e['text'] = 'USAID asked Facebook, Twitter and YouTube to remove content'
    P.append(('X', '"USAID asked ... to remove" in the headline', p_asked))

    def p_flag(s):
        e = el(s, 'cardwords', 'starts a thread'); e['text'] = e['text'].replace('starts a thread with the GEC:', 'flagged content to the GEC:')
    P.append(('X', '"USAID flagged" in the card\'s own words', p_flag))

    def p_pressed(s):
        e = el(s, 'kicker'); e['text'] = e['text'] + ': USAID pressed the platforms'
    P.append(('X', '"pressed" in the card\'s own words', p_pressed))

    def p_held(s):
        e = el(s, 'cardwords', 'replying in the thread'); e['text'] = ', after the meeting took place:'
    P.append(('X', 'the meeting said to have taken place', p_held))

    def p_matter(s):
        e = el(s, 'cardwords', 'replying in the thread'); e['text'] += ' the Nov. 15 e-mail and the December thread are one matter:'
    P.append(('X', 'the Ethiopia message and the December thread said to be one matter', p_matter))

    def p_cause(s):
        e = el(s, 'cardwords', 'starts a thread'); e['text'] = e['text'].replace('starts a thread with the GEC:', 'starts a thread with the GEC in response to the Nov. 15 e-mail:')
    P.append(('X', 'one line said to follow from another', p_cause))

    def p_centre(s):
        e = el(s, 'quote', 'questions about how'); c = s.cl['Q:elev']
        cut = 'questions about how we elevate content moderation issues'
        e['text'] = '"' + cut + '"'; c['value'] = cut
    P.append(('CEN', 'the centre cut short', p_centre))

    def p_centre_small(s):
        next(r for r in s.spec['rows'] if r.get('red'))['big'] = []
    P.append(('CEN', 'the centre not in large type', p_centre_small))

    def p_name(s):
        e = el(s, 'role', 'Senior Advisor, Technology'); e['text'] = 'Alexis Frisbie, ' + e['text']
    P.append(('NAME', 'a blacked-out name guessed', p_name))

    def p_cc(s):
        e = el(s, 'cardwords', 'a contractor by the signature'); e['text'] = e['text'].replace('a contractor by the signature', 'copying Samaruddin K. Stewart')
    P.append(('NAME', 'a name printed in a Cc line drawn', p_cc))

    def p_nofoot(s):
        e = el(s, 'foot'); e['text'] = e['text'].replace("The writers' names are blacked out on these pages: each writer is named by the title its signature prints.", '')
    P.append(('NAME', 'the foot without the line on blacked-out names', p_nofoot))

    def after(s, has, **kw):          # an element drawn after the one that holds these words
        i = next(i for i, e in enumerate(s.el) if has in e['text'])
        s.el.insert(i + 1, dict(s.el[i], **kw))

    def p_box(s):
        s.spec['rows'].append({'box': 'cbox', 'voice': 'caution', 'src': [], 'items': []})
        after(s, 'p. 317 (STATE', element='c1.undate99', kind='undate', text='On the same pages', claims='K:order', whose_words='')
    P.append(('CAU', 'a box beside the dated lines, with its label "On the same pages", drawn', p_box))

    def p_label(s):
        after(s, 'p. 317 (STATE', element='c1.cardwords99', kind='cardwords', text='On the same pages', claims='K:order', whose_words='')
    P.append(('CAU', 'the label "On the same pages" alone drawn', p_label))

    def p_reply(s):
        s.cl['Q:hold'] = dict(s.cl['Q:eng'], id='Q:hold', value=HOLD, page='319')
        after(s, 'I plan on being part', element='c1.quote98', text='"' + HOLD + '"', claims='Q:hold', whose_words='usaid')
    P.append(('CAU', 'the reply "Yes, let\'s hold off for now." drawn', p_reply))

    def p_green(s):
        e = el(s, 'key'); e['text'] += ' Green: what cuts against it, on the same pages.'
    P.append(('CAU', "words on green in the key", p_green))

    def p_green_short(s):
        e = el(s, 'key'); e['text'] += ' Green: both.'
    P.append(('CAU', 'a colour in the key that no dated line has', p_green_short))

    def p_limit(s):
        s.cl['Q:limit'] = dict(s.cl['Q:eng'], id='Q:limit', value=LIMIT)
        after(s, 'regular ongoing', element='c1.quote99', text='"' + LIMIT + '"', claims='Q:limit', whose_words='gec')
    P.append(('CAU', "the GEC's own limit drawn", p_limit))

    def p_infoot(s):
        el(s, 'foot')['text'] += ' No page of the thread shows that a meeting took place.'
    P.append(('CAU', 'what no page shows drawn in the foot', p_infoot))

    def lim(a, b):
        def f(s):
            assert a in s.limits, a
            s.limits = s.limits.replace(a, b)
        return f
    P.append(('LIM', 'the reply of p. 319 with a word changed in Limits', lim("let's hold off for now", "let's call it off for now")))
    P.append(('LIM', 'the reply of p. 319 taken out of Limits', lim('"' + HOLD + '"', 'a reply')))
    P.append(('LIM', 'the hold said to stand on p. 320, which does not print it', lim('(State2_Part_15, p. 319). The card', '(State2_Part_15, p. 320). The card')))
    P.append(('LIM', '"No page shows" without "of the thread" in Limits', lim('No page of the thread shows that a meeting', 'No page shows that a meeting')))
    P.append(('LIM', 'Limits without the order of the day', lim('The hold is not the end of the thread.', '')))
    P.append(('LIM', "Limits without the sentence that the Nov. 15 e-mail is the GEC's", lim("The message of Nov. 15, 2021 is the GEC's", 'The message of Nov. 15, 2021 is there')))

    def p_stay(s):
        e = el(s, 'cardwords', 'the writer was connected'); e['text'] = e['text'].replace('was connected to two people', 'was introduced to two people')
    P.append(('KW', 'a changed word in the who-line of the red row', p_stay))

    def p_files(s):
        e = el(s, 'foot'); e['text'] = e['text'].replace('State Department records on the Global Engagement Center, released on Senator Rand Paul\'s Senate page', 'the USAID Files')
    P.append(('SRC', 'the source called the USAID Files', p_files))

    def p_177(s):
        e = el(s, 'cardwords', 'replying in the thread'); e['text'] += ' On Nov. 12, 2021 the National Security Council introduced Meta to USAID.'
    P.append(('P177', 'the line of the USAID Files of Nov. 12, 2021 drawn', p_177))

    def p_gloss(s):
        e = el(s, 'cardwords', "to State's AF"); e['text'] = e['text'].replace("State's AF", "State's AF (the Bureau of African Affairs)")
    P.append(('LET', 'a gloss of letters the page does not spell out', p_gloss))

    def p_org(s):
        e = el(s, 'cardwords', 'replying in the thread'); e['text'] = ', replying with Internews in the thread:'
    P.append(('ORG', 'an organization named', p_org))

    def p_pron(s):
        e = el(s, 'cardwords', 'the writer was connected'); e['text'] = e['text'].replace('the writer was connected', 'she was connected')
    P.append(('PR', 'a pronoun for a writer', p_pron))

    def p_num(s):
        e = el(s, 'cardwords', 'replying in the thread'); e['text'] = ', one of 23,908 State pages:'
    P.append(('NUM', 'a count in the card\'s own words', p_num))

    def p_uid(s):
        e = el(s, 'cardwords', 'Two of the four'); e['text'] += ' (lead_quote c2)'
    P.append(('U', 'a folder or column name drawn', p_uid))

    def p_role(s):
        el(s, 'role', 'Program Lead').__setitem__('text', 'Program Director')
    P.append(('N', 'a title not as its page prints it', p_role))

    def p_q4(s):
        e = el(s, 'cardwords', 'starts a thread'); e['text'] += ' "take it down"'
    P.append(('Q4', 'a quoted run in no quotation', p_q4))

    def p_v(s):
        el(s, 'mast')['claims'] = 'F:nowhere'
    P.append(('V', 'an element citing a claim that does not exist', p_v))

    def p_red(s):
        next(r for r in s.spec['rows'] if r.get('did') == 'd1215b')['red'] = 'eng'
    P.append(('RED', 'a second red element', p_red))

    def p_long(s):
        e = el(s, 'quote', 'We have had regular'); c = s.cl['Q:eng']
        t = c['value'] + " and I'd be happy to discuss our approach and share insights"
        c['value'] = t; e['text'] = '"' + t + '"'
    P.append(('Q3', 'a quotation over 25 words', p_long))

    def p_whose(s):
        el(s, 'quote', 'questions about how')['whose_words'] = 'gec'
    P.append(('K', 'whose words wrong (the centre given to the GEC)', p_whose))

    def p_kw(s):
        e = el(s, 'cardwords', 'Two of the four'); e['text'] = e['text'].replace('Two of the four', 'Two of the five')
    P.append(('KW', "a line of the card's own words not its card-words row", p_kw))

    def p_order(s):
        a = el(s, 'date', 'Nov. 15'); a['text'] = 'Dec. 25, 2021'; s.cl['D:d1115']['value'] = 'Dec. 25, 2021'; s.cl['D:d1115']['printed_as'] = '25 Dec 2021'
    P.append(('D', 'a date out of order', p_order))

    def p_qpage(s):
        c = s.cl['Q:jan4']; c['document'] = 'State3_Part_01_pp_00001-00441.pdf'; c['page'] = '429'
        s.L['g1'] = dict(s.L['g1'], file='State3_Part_01_pp_00001-00441.pdf', page='429')
    P.append(('Q2', 'a quotation set on a page that does not print it', p_qpage))

    def p_w(s):
        s.part.pop('b1', None)
    P.append(('W', 'a lead quotation drawn in part without its left-out words in the open', p_w))
    return P


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--control', action='store_true')
    a = ap.parse_args()
    s0 = State()
    if not a.control:
        bad = check(s0)
        for r in RULES:
            print(f'{r}: ' + ('ok' if not bad[r] else 'FAIL ' + '; '.join(bad[r][:4])))
        n = sum(len(v) for v in bad.values())
        print(f'CHECK PASS {len(s0.el)} elements' if n == 0 else f'CHECK FAIL ({n} faults)')
        sys.exit(0 if n == 0 else 1)
    P = plants(s0)
    got = 0
    for rule, what, f in P:
        s = copy.deepcopy(s0)
        f(s)
        bad = check(s)
        hit = bool(bad[rule])
        got += hit
        print(f'{"reported" if hit else "MISSED"} by {rule}: {what}' + (f' ({bad[rule][0][:90]})' if hit else ''))
    print(f'CONTROL PASS: {got} of {len(P)} changes reported' if got == len(P) else f'CONTROL FAIL: {got} of {len(P)} changes reported')
    sys.exit(0 if got == len(P) else 1)


if __name__ == '__main__':
    main()
