"""check_figure.py: checks every element of the roster card against its claims, the roster's lines and the page text. Python only; reads only
files beside it (elements.tsv, claims.tsv, REPRODUCE.md, data/).

  python3 -I -B check_figure.py [--control]

One line per rule; the run ends "CHECK PASS <n> elements" or "CHECK FAIL". The rules:
  V    every claim an element cites is in claims.tsv; every element cites one
  Q1   every quotation drawn is one line of the roster (data/lead_quotes.tsv), whole, after folding (typographic marks made plain, white
       space collapsed), on that line's file and page; every line of the roster is drawn once
  Q2   and stands in the text of that page (data/pages.tsv)
  Q4   a run in quotation marks stands in no line of the card's own words
  K    whose words: every quotation's whose_words is the column whose of its roster line
  CEN  the centre: "The Project is supported by technical assistance and a sub-grant from the USAID.", whole, in the largest type, in the row of
       Feb. 1, 2022, beside the e-mail's sentence to the Twitter address; it is the one red row
  CNT  the number drawn large is the number of dated rows, drawn once; the headline is the sentence the number counts, word for word
  ROWS the rows are the twelve matters, each with one date, one source line, at least one platform mark and its own quotation
  X    the card's own words never say that anything was removed or taken down, that a company was asked, told or contacted by USAID, that USAID
       sent, flagged or pressed anything, or that one thing followed from another
  ROW  what a single row must not say, row by row (the table ROWX below): for example that USAID attended, that a call took place, that USAID
       paid for the Tech Challenge, what the letters of the gifct.org address stand for, who made the review
  STR  the handling line printed with a line through it on p. 84 of State1_Part_12 is drawn and quoted nowhere, in REPRODUCE.md neither
  P    every platform mark stands behind words its page prints (data/platforms.tsv), and belongs to its row
  TOT  no total of platforms or companies, and no number in the card's own words but the number of matters, 23,908 pages and the years
  CAU  nothing stands beside the rows: no key, no box, no sentence on what the pages do not show
  LIM  what cuts against the card stands in REPRODUCE.md, Limits, each quotation there on a page of data/pages.tsv
  NAME no writer's name: no element of kind name; the surnames the pages print are not drawn; the foot says once how names stand
  SRC  the foot names the State Department records released on Senator Rand Paul's Senate page, and nothing says "the USAID Files"
  ORG  every capitalised word in the card's own words is a word of the lexicon below
  PR   no pronoun for any person outside quotation marks
  U    no row id or folder name is drawn, but the files' names on a source line
  T    every file and page on a source line is in data/pages.tsv with the number printed on that page
  S    each row's source line names every page its quotations, titles, dates and platform marks stand on
  D    every date's line stands on its page; the day it prints is a day drawn; the rows run in order of their days
  N    every title stands on its page as drawn
  KW   every line in the card's own words is its line in data/card_words.tsv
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
RULES = 'V Q1 Q2 Q4 K CEN CNT ROWS X ROW STR P TOT CAU LIM NAME SRC ORG PR U T S D N KW'.split()
CENTRE = 'The Project is supported by technical assistance and a sub-grant from the USAID.'
HEAD = "matters in the State Department's records put USAID on a page with a named platform"
ORDER = ['R2', 'R14', 'R3', 'R12', 'R4', 'R5', 'R6', 'R8', 'R7', 'R13', 'R9', 'R10']
MONTHS = 'january february march april may june july august september october november december'.split()
PRON = re.compile(r'\b(he|she|him|her|his|hers|himself|herself|they|them|their)\b', re.I)
COMP = r'(Facebook|Meta|Twitter|YouTube|Google|TikTok|Instagram|WhatsApp|Microsoft|Discord|the platforms?|platforms|a platform|the compan(y|ies)|companies|a company)'
X_PAT = re.compile(r"\bremov(e|es|ed|al|ing)\b|\b(take|takes|took|taken|taking) (it |them |content |posts |anything )?down\b|takedown|censor|"
                   r"\b(ask|asks|asked|tell|tells|told|urge[ds]?|press(es|ed)?|contact(s|ed)?|order(s|ed)?) " + COMP + r"|"
                   r"USAID (\w+ ){0,3}(sends?|sent|flag(s|ged)?|contact(s|ed)?|press(es|ed)?|wrote|writes|told|tells|emailed|e-mails)\b|"
                   r"\bflag(s|ged|ging)?\b|\bcontact(s|ed)\b|because|led to|in response|as a result|prompted|therefore|so that", re.I)
NAMELABEL = r"\b[A-Z][a-z]+ [A-Z][a-z]+,? (an |the )?addressees?\b|\b[A-Z][a-z]+ [A-Z][a-z]+ (\(|with )(a |the )?(USAID|CPS|DDI|E&E)"          # a name set before an office label
ROWX = {'R2': r"USAID (\w+ ){0,3}with Twitter|\bpa(id|ys|yment)\b|\bfund(s|ed|ing)?\b|\$|Inform[sa]\b",
        'R3': r"to Facebook\b|\bUSAID'?s? (e-mail|message|call)\b|USAID call|a Facebook address",
        'R4': r"\b(raised|meeting|met|took place|was held)\b|to (Facebook|Twitter|YouTube)\b",
        'R5': r"USAID to\b|USAID address|from USAID|USAID's (report|e-mail)|\bflag",
        'R6': r"took place|\bcall\b|\bspoke\b|\btalk(s|ed)\b|\bmet\b|\bmeeting\b|USAID to\b",
        'R7': r"USAID to\b|USAID writer|USAID reports",
        'R8': r"attend|took place|joined|took part|was held|GIFCT|Global Internet Forum|counter[- ]terror|\bmeets\b|\bUSAID (staff|official)",
        'R9': r"NORC|University|\bauthors?\b|made (for|by) USAID|commissioned|\bUSAID (asks|asked)|recommend",
        'R10': r"with YouTube|to YouTube|YouTube (address|staff|gave)|USAID (monitors|monitored)",
        'R12': r"attend|took place|was held|\bmet\b|\bsent by\b|\bfrom (the )?(State|GEC)\b|\babout\b|\bon (Ethiopia|Sudan)\b|\bon \w+day\b|\bUSAID (staff|official|writer)|Hughes|\bRaj\b|" + NAMELABEL,
        'R13': r"\bcame\b|attend|took place|was held|\bmet\b|forwarded by|\bfrom (the )?(State|GEC)\b|\bUSAID (staff|official|writer)|\bEng\b|Catherine|" + NAMELABEL,
        'R14': r"\binvited\b|\binvitation\b|\bcame\b|attend|took place|was held|\bguests?\b|\bUSAID (staff|official)s? (were|was|came)|Henquinet|Atlantic Council"}
STRUCK = re.compile(r'SENSITIVE\s+BUT\s+UNCLASSIFIED', re.I)
NAMES = re.compile(r"Hughes|Pickles|Belogolova|Kirkham|Milaninia|Stewart|Samaruddin|Diana\b|Yamron|Parry|Kutner", re.I)
CAUT = re.compile(r"\bno page\b|does not show|do not show|on the same pages|cuts? against|\bnot that\b|\bonly that\b|caution|\blimits?\b", re.I)
LEXICON = set('''State Department State's Department's USAID GEC GEC's Global Engagement Center Center's AF Facebook Twitter YouTube Meta U.S U.S.-Africa Africa Tech Challenge
The A An Its Named To Cc Embassy Khartoum Ethiopia Côte Ivoire USAID/Côte Source Senator Rand Paul's Senate Paris Yoel Roth'''.split())
OWN = ('cardwords', 'kicker', 'headline', 'number', 'column', 'foot', 'mast')
# what Limits must hold: (words in Limits, the quotation there, file, page)
SAID = ['In none of the rows does a USAID writer write to a company.', 'no USAID address stands on the e-mail', 'no line asks for anything to be taken down',
        'No page given shows that a call took place.', 'It is an invitation: nothing on the page says who attended.', 'is monitoring of a platform, not an exchange with a company',
        'An exchange with a company that never prints USAID or one of the nine labels is outside the roster.',
        'What the number is not.', 'A page that speaks of USAID in other words was not found.', 'Aug. 30, 2021 is the weakest row: a suggested list.',
        'No page read shows that anyone on the list was invited or came.', 'rest on office labels']
HELD = [('This is a public report that can be shared broadly.', 'State3_Part_08', '331'), ('the autonomy of the monitoring team is protected', 'State3_Part_08', '333'),
        ("Yes, let's hold off for now.", 'State2_Part_15', '319'), ('Are both of you available for a call sometime next week?', 'State3_Part_11', '107'),
        ('wanted to flag this for you, see if you and your teams had seen/been made aware of anything along those lines yourselves', 'State3_Part_15', '281'),
        ('faced important limitations to accessing WhatsApp and Facebook data', 'State2_Part_08', '84'),
        ('We caution that there is insufficient evidence to definitely evaluate the effectiveness of platform alterations as a group', 'State1_Part_12', '130'),
        ('Attached please find our suggested list of invitees.', 'State3_Part_10', '416'),
        ("We've included nearly 300 names to build out the list, but we are happy to trim it down however your team prefers.", 'State3_Part_10', '416')]


def tsv(p, raw=False):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE if raw else csv.QUOTE_MINIMAL))


def fold(t):
    for a, b in (('‘', "'"), ('’', "'"), ('“', '"'), ('”', '"'), ('–', '-'), ('—', '-'), ('\xa0', ' ')):
        t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t).strip()


def nosp(t):
    return re.sub(r'\s+', '', fold(t))


def days(t):
    """(year, month, day) tuples of a date as drawn or printed; a month and a year alone give day 0"""
    t = fold(t); out = []
    mon = lambda w: next((i for i, n in enumerate(MONTHS, 1) if len(w) >= 3 and n.startswith(w.lower())), None)
    for d, m, y in re.findall(r'\b(\d{1,2}) ([A-Za-z]{3,9}) (\d{4})\b', t):
        if mon(m):
            out.append((int(y), mon(m), int(d)))
    for m, d, d2, y in re.findall(r'\b([A-Za-z]{3,9})\.? (\d{1,2})(?: (?:to|and) (\d{1,2}))?,? (\d{4})\b', t):
        if mon(m):
            out += [(int(y), mon(m), int(x)) for x in (d, d2) if x]
    if not out:
        out = [(int(y), mon(m), 0) for m, y in re.findall(r'\b([A-Za-z]{3,9})\.? (\d{4})\b', t) if mon(m)]
    return out


def unquoted(t):
    return re.sub(r'"[^"]*"', ' ', t)


class State:
    def __init__(self):
        D = HERE / 'data'
        self.el = tsv(HERE / 'elements.tsv')
        self.cl = {c['id']: c for c in tsv(HERE / 'claims.tsv')}
        self.L = {r['lid']: r for r in tsv(D / 'lead_quotes.tsv')}
        self.p = {r['pid']: r for r in tsv(D / 'people.tsv')}
        self.c = {r['cid']: r for r in tsv(D / 'platforms.tsv')}
        self.k = {r['kid']: r for r in tsv(D / 'card_words.tsv')}
        self.spec = json.loads((D / 'cards.json').read_text(encoding='utf-8'))
        self.pg = {(r['file'], r['page']): r for r in tsv(D / 'pages.tsv', raw=True)}
        self.pages = {k: json.loads(v['page_text_as_json_string']) for k, v in self.pg.items()}
        self.rep = (HERE / 'REPRODUCE.md').read_text(encoding='utf-8')


def rows_of(s):
    """the elements of each row, in order: a row opens at its date and runs to its last platform mark"""
    out, cur = [], None
    for e in s.el:
        if e['kind'] == 'date':
            cur = [e]; out.append(cur)
        elif e['kind'] == 'foot':
            cur = None
        elif cur is not None:
            cur.append(e)
    return out


def check(s):
    bad = {r: [] for r in RULES}
    cl, E = s.cl, s.el
    ids = lambda e: [cl[c] for c in e['claims'].split() if c in cl]
    page = lambda c: s.pages.get((c.get('document'), str(c.get('page'))), '')
    for e in E:
        if not e['claims'].split():
            bad['V'].append(f"{e['element']}: cites no claim")
        for c in e['claims'].split():
            if c not in cl:
                bad['V'].append(f"{e['element']}: cites {c}, not in claims.tsv")
    quotes = [e for e in E if e['kind'] == 'quote']
    drawn = []
    for e in quotes:
        c = next((c for c in ids(e) if c['kind'] == 'quote'), None)
        if not c:
            bad['Q1'].append(f"{e['element']}: a quotation that cites no quotation claim"); continue
        L = s.L.get(c['passage']); drawn.append(c['passage'])
        if fold(e['text']) != '"' + fold(c['value']) + '"':
            bad['Q1'].append(f"{e['element']}: drawn text is not its claim's words")
        if L is None or fold(c['value']) != fold(L['words']) or (L['file'], L['page']) != (c['document'], str(c['page'])):
            bad['Q1'].append(f"{e['element']}: not the whole roster line {c['passage']} on {c['document']} p. {c['page']}")
        if nosp(c['value']) not in nosp(page(c)):
            bad['Q2'].append(f"{e['element']}: not on {c['document']} p. {c['page']}")
        if L is not None and e['whose_words'] != L['whose']:
            bad['K'].append(f"{e['element']}: whose_words {e['whose_words']!r}, the roster's {L['whose']!r}")
    if sorted(drawn) != sorted(s.L):
        bad['Q1'].append('the lines drawn are not the lines of the roster, each once')
    own = [e for e in E if e['kind'] in OWN]
    for e in own:
        if '"' in fold(e['text']):
            bad['Q4'].append(f"{e['element']}: a quoted run in the card's own words")
    # CEN, CNT, ROWS
    R = rows_of(s); spec = s.spec['rows']
    reds = [r for r in spec if r.get('red')]
    cen = [e for e in quotes if fold(e['text']) == '"' + CENTRE + '"']
    big = [(r['row'], ln[1]) for r in spec for ln in r['lines'] if ln[0] == 'big']
    tp = s.spec['type_px']
    if len(cen) != 1:
        bad['CEN'].append('the centre is not drawn whole, once')
    if [r['row'] for r in reds] != ['R5'] or big != [('R5', 'R5')]:
        bad['CEN'].append('the centre is not the one red row of Feb. 1, 2022 in large type')
    if any(v >= tp['big'] for k, v in tp.items() if k not in ('big', 'number')):
        bad['CEN'].append('the centre is not the largest line of type')
    five = next((r for r in R if r[0]['text'] == 'Feb. 1, 2022'), [])
    if not any(e['kind'] == 'quote' and 'Q:R5b' in e['claims'].split() for e in five) or not any(e in five for e in cen):
        bad['CEN'].append("the row of Feb. 1, 2022 does not hold the e-mail's sentence and the acknowledgement")
    num = [e for e in E if e['kind'] == 'number']
    if len(num) != 1 or num[0]['text'] != str(len(R)) or len(R) != len(spec):
        bad['CNT'].append(f"the number drawn {[e['text'] for e in num]} is not the number of rows, {len(R)}")
    hd = [e for e in E if e['kind'] == 'headline']
    if len(hd) != 1 or hd[0]['text'] != HEAD:
        bad['CNT'].append('the headline is not the sentence the number counts')
    if [r['row'] for r in spec] != ORDER:
        bad['ROWS'].append('the rows are not the twelve matters in order')
    for r, sp in zip(R, spec):
        kinds = [e['kind'] for e in r]
        if kinds.count('date') != 1 or kinds.count('source') != 1 or 'platform' not in kinds or 'quote' not in kinds:
            bad['ROWS'].append(f"{r[0]['element']}: a row without its date, quotation, source line or platform mark")
        for e in r:
            for c in e['claims'].split():
                if c.startswith('Q:') and not re.fullmatch(sp['row'] + 'b?', c[2:]):
                    bad['ROWS'].append(f"{e['element']}: quotation {c} in row {sp['row']}")
        words = ''.join(e['text'] if e['kind'] == 'cardwords' else ' ' for e in r if e['kind'] in ('cardwords', 'role'))
        m = re.search(ROWX[sp['row']], words) if sp['row'] in ROWX else None
        if m:
            bad['ROW'].append(f"{r[0]['text']}: {m.group(0)!r} in the row's own words")
        for e in r:
            if e['kind'] != 'platform':
                continue
            c = next((s.c.get(x[2:]) for x in e['claims'].split() if x.startswith('C:')), None)
            if not c or c['row'] != sp['row'] or c['platform'] != e['text']:
                bad['P'].append(f"{e['element']}: {e['text']!r} is no mark of row {sp['row']}")
            elif nosp(c['printed_on_the_page']) not in nosp(s.pages.get((c['file'], c['page']), '')) or \
                    not re.search({'Discord': 'discordapp', 'Facebook': 'Facebook', 'Meta': 'meta'}.get(e['text'], e['text']), c['printed_on_the_page'], re.I):
                bad['P'].append(f"{e['element']}: the page does not print the words behind {e['text']!r}")
        if sorted(e['text'] for e in r if e['kind'] == 'platform') != sorted(c['platform'] for c in s.c.values() if c['row'] == sp['row']):
            bad['P'].append(f"row {sp['row']}: its marks are not those of data/platforms.tsv")
    # the card's own words
    for e in own:
        t = unquoted(e['text'])
        m = X_PAT.search(t)
        if m:
            bad['X'].append(f"{e['element']}: {m.group(0)!r} in the card's own words")
        for w in re.findall(r"[A-ZÀ-Þ][\w'.-]*(?:/[\w']+)?", t):
            if w.rstrip('.') not in LEXICON:
                bad['ORG'].append(f"{e['element']}: {w!r} is no word of the lexicon (an organization or person named?)")
        if e['kind'] != 'number':
            tt = re.sub(r'\b23,908 released pages\b|^2021 to 2024,', ' ', t)
            if re.search(r'\d|\b(two|three|four|five|six|seven|eight|nine|ten|eleven) (platforms|companies|times)\b', tt, re.I):
                bad['TOT'].append(f"{e['element']}: a number in the card's own words: {tt.strip()[:60]!r}")
        if CAUT.search(t):
            bad['CAU'].append(f"{e['element']}: {CAUT.search(t).group(0)!r}: a caution on the card")
        if PRON.search(t):
            bad['PR'].append(f"{e['element']}: a pronoun outside quotation marks")
    known = set(OWN) | {'quote', 'role', 'date', 'source', 'platform'}
    for e in E:
        if e['kind'] == 'name':
            bad['NAME'].append(f"{e['element']}: a name drawn")
        elif e['kind'] not in known:
            bad['CAU'].append(f"{e['element']}: an element of kind {e['kind']}: nothing stands beside the rows")
        if NAMES.search(e['text']):
            bad['NAME'].append(f"{e['element']}: {NAMES.search(e['text']).group(0)!r}: a name drawn")
        if re.search(r'USAID Files', e['text'], re.I):
            bad['SRC'].append(f"{e['element']}: names the USAID Files")
        if STRUCK.search(e['text']):
            bad['STR'].append(f"{e['element']}: the struck handling line is drawn")
        t = e['text']
        if e['kind'] == 'source':
            for f_ in {k[0] for k in s.pg}:
                t = t.replace(f_, '')
        if re.search(r'\bR\d{1,2}b?\b|\w+_\w+', t):
            bad['U'].append(f"{e['element']}: a row id or folder name drawn")
    if STRUCK.search(s.rep):
        bad['STR'].append('REPRODUCE.md quotes the struck handling line')
    foot = [e for e in E if e['kind'] == 'foot']
    if len(foot) != 1 or "State Department records on the Global Engagement Center, released on Senator Rand Paul's Senate page" not in foot[0]['text']:
        bad['SRC'].append('the foot does not name the State Department records released on the Senate page')
    if 'USAID Files' in s.rep:
        bad['SRC'].append('REPRODUCE.md says the USAID Files')
    if sum(e['text'].count("The writers' names are blacked out or not drawn") for e in E) != 1:
        bad['NAME'].append('the foot does not say once how names stand')
    if any(p_['name'] for p_ in s.p.values()):
        bad['NAME'].append('people.tsv gives a name')
    # LIM
    m = re.search(r'^## Limits\n(.*?)^## ', s.rep, re.S | re.M)
    lim = fold(m[1]) if m else ''
    for w in SAID:
        if w not in lim:
            bad['LIM'].append(f'Limits does not say: {w!r}')
    for w, f_, p_ in HELD:
        pt = next((v for k, v in s.pages.items() if k[0].startswith(f_ + '_') and k[1] == p_), '')
        if '"' + w + '"' not in lim or nosp(w) not in nosp(pt):
            bad['LIM'].append(f'not in Limits, or not on {f_} p. {p_}: {w[:50]!r}')
    # T, S, D
    last = None
    for r in R:
        src = next((e for e in r if e['kind'] == 'source'), None)
        if src is None:
            bad['S'].append(f"{r[0]['element']}: a row without a source line"); continue
        named = set()          # the row's own pages first; a page named after a label ("USAID label: ...") is the basis of an office label
        parts = src['text'].split(' · ')
        for i_, part in enumerate(parts):
            mm = re.fullmatch(r"(?:(USAID labels?): )?(\S+\.pdf), pp?\. ([\d, ]+) \((.+)\)", part)
            ps = mm[3].split(', ') if mm else []
            nums = mm[4].split(', ') if mm else []
            if not mm or len(ps) != len(nums) or (i_ == 0) != (mm[1] is None):
                bad['T'].append(f"{src['element']}: not a file, its pages and their numbers ({part[:40]!r})"); continue
            for p_, n_ in zip(ps, nums):
                if s.pg.get((mm[2], p_), {}).get('number_printed_on_the_page') != n_:
                    bad['T'].append(f"{src['element']}: {mm[2]} p. {p_} does not print {n_} in data/pages.tsv")
            named |= {(mm[2], p_) for p_ in ps}
        label = any(e['kind'] == 'cardwords' and 'USAID office label' in e['text'] for e in r)
        if label != (len(parts) > 1):
            bad['S'].append(f"{src['element']}: a row on an office label names the page of its basis, and only such a row")
        for e in r:
            for c in ids(e):
                if c['kind'] in ('quote', 'role', 'date', 'platform') and (c['document'], str(c['page'])) not in named:
                    bad['S'].append(f"{src['element']}: does not name {c['document']} p. {c['page']} ({c['id']})")
        e = r[0]; got = []
        for c in ids(e):
            if nosp(c['where'].split(': ', 1)[-1]) not in nosp(page(c)) or fold(c['printed_as']) not in fold(c['where']):
                bad['D'].append(f"{e['element']}: date line not on {c['document']} p. {c['page']}")
            got += days(c['printed_as'])
            if c['value'] != e['text']:
                bad['D'].append(f"{e['element']}: draws {e['text']!r}, the claim {c['value']!r}")
        if sorted(set(got)) != sorted(set(days(e['text']))) or not got:
            bad['D'].append(f"{e['element']}: draws {e['text']!r}, the pages print {got}")
        if last and days(e['text']) and days(e['text'])[0] < last:
            bad['D'].append(f"{e['element']}: out of order")
        last = (days(e['text']) or [last])[0]
    for e in E:
        for c in ids(e):
            if c['kind'] == 'role' and (nosp(c['printed_as']) not in nosp(page(c)) or c['value'] != c['printed_as'] or e['text'] != c['value']):
                bad['N'].append(f"{e['element']}: title {e['text']!r} not as printed on {c['document']} p. {c['page']}")
    # KW
    seen = set()
    for i, e in enumerate(E):
        ks = [c for c in e['claims'].split() if c.startswith('K:')]
        if e['kind'] in OWN and e['kind'] != 'foot' and not ks:
            bad['KW'].append(f"{e['element']}: a line of the card's own words without a card-words claim")
        for c in ks:
            if c in seen:
                continue
            seen.add(c)
            idx = [j for j, x in enumerate(E) if c in x['claims'].split()]
            a, b = idx[0], idx[-1]
            while a > 0 and E[a - 1]['kind'] == 'role':
                a -= 1
            text = ''.join(x['text'] for x in E[a:b + 1])
            if text != s.k.get(c[2:], {}).get('drawn') or text != cl.get(c, {}).get('value'):
                bad['KW'].append(f"{c}: the line as drawn {text[:60]!r} is not its line in data/card_words.tsv")
    return bad


def plants():
    P = []

    def el(s, kind, has=''):
        return next(e for e in s.el if e['kind'] == kind and has in e['text'])

    def sub(kind, has, a, b, claim=None):
        def f(s):
            e = el(s, kind, has); assert a in e['text'], (kind, has, a)
            e['text'] = e['text'].replace(a, b, 1)
            if claim:
                s.cl[claim]['value'] = s.cl[claim]['value'].replace(a, b, 1)
        return f

    def add(**kw):
        def f(s):
            s.el.insert(-1, dict(s.el[0], whose_words='', **kw))
        return f

    def lim(a, b):
        def f(s):
            t = fold(s.rep); i = s.rep.index('## Limits')
            pat = re.compile(r'\s+'.join(map(re.escape, a.split())))
            assert pat.search(s.rep, i), a
            s.rep = s.rep[:i] + pat.sub(lambda m: b, s.rep[i:], count=1)
        return f
    cw = 'cardwords'
    P += [('Q1', 'a changed word in a quotation, drawn and claimed alike', sub('quote', 'agreed to help', 'agreed to help', 'agreed to', 'Q:R2')),
          ('Q1', 'the long quotation of April 24 cut short', sub('quote', 'there are reports', ' (as well as Meta platforms)', '', 'Q:R7')),
          ('CEN', 'the centre cut short', sub('quote', 'The Project is', 'technical assistance and ', '', 'Q:R5'))]

    def p_page(s):
        s.cl['Q:R5']['page'] = '333'
    P += [('Q2', 'a wrong page for the centre', p_page)]

    def p_small(s):
        s.spec['type_px']['big'] = 15
    P += [('CEN', 'the centre in small type', p_small)]

    def p_red(s):
        s.spec['rows'][2]['red'] = 'R4'
    P += [('CEN', 'a second red row', p_red)]
    P += [('K', 'the centre given to the GEC', lambda s: el(s, 'quote', 'The Project is').__setitem__('whose_words', 'gec')),
          ('CNT', 'the number 13 (a thirteenth matter the table does not hold)', sub('number', '', '12', '13')),
          ('CNT', 'the number 9, the count before the picture pages were searched', sub('number', '', '12', '9')),
          ('CNT', '"USAID contacted platforms" in the headline', sub('headline', '', HEAD, 'times USAID contacted platforms')),
          ('X', '"USAID contacted platforms 9 times"', sub('headline', '', HEAD, 'times USAID contacted platforms'))]

    def p_row(s):
        s.spec['rows'].pop(); i = next(i for i, e in enumerate(s.el) if e['text'] == 'May 2024')
        del s.el[i:-1]
    P += [('ROWS', 'a row left out', p_row), ('CNT', 'a row left out and the number kept', p_row)]
    P += [('X', '"asked Twitter"', sub(cw, 'sends a social media', 'sends a social media monitoring report on Ethiopia:', 'asked Twitter about Ethiopia:')),
          ('X', '"remove"', sub(cw, 'sends a social media', 'sends a social', 'sends, for posts to be removed, a social')),
          ('X', '"take down"', sub(cw, 'State to Twitter staff', 'State to Twitter staff', 'State wants Twitter to take it down')),
          ('X', '"USAID sent"', sub(cw, 'The GEC to a Twitter', 'The GEC to a Twitter address.', 'USAID sent Twitter a report.')),
          ('X', '"USAID flagged"', sub(cw, 'State to Twitter staff', 'State to Twitter staff', 'USAID flagged posts')),
          ('X', 'one thing said to follow from another', sub(cw, "'s AF and USAID", ' to State', ', in response to a leak, to State')),
          ('ROW', 'Feb. 5, 2021: USAID said to work with Twitter', sub(cw, 'weekly report', 'Twitter is on the list of partners:', 'USAID works with Twitter:')),
          ('ROW', 'Feb. 5, 2021: a sum', sub(cw, 'weekly report', 'Twitter is', 'USAID paid. Twitter is')),
          ('ROW', 'Feb. 5, 2021: the partner the text layer misprints', sub(cw, 'weekly report', 'Twitter is', 'Twitter and Informs are')),
          ('ROW', 'Nov. 15, 2021: the message addressed to Facebook', sub(cw, "'s AF and USAID", "to State's AF", "to Facebook, State's AF")),
          ('ROW', 'Dec. 2021: a meeting', sub(cw, ', to the GEC:', ', to the GEC:', ', before the meeting with the GEC:')),
          ('ROW', 'Feb. 1, 2022: a USAID address on the e-mail', sub(cw, 'The GEC to a Twitter', 'address.', 'address, a USAID address in copy.')),
          ('ROW', 'March 7, 2023: "the call took place"', sub(cw, 'Embassy Khartoum', 'looped in.', 'looped in; the call took place.')),
          ('ROW', 'April 24, 2023: USAID as the writer', sub(cw, 'State to Twitter staff', 'State to Twitter staff', 'A USAID writer to Twitter staff')),
          ('ROW', 'April 10, 2023: USAID attended', sub(cw, 'An invitation from', 'a USAID address beside', 'USAID attended beside')),
          ('ROW', 'April 10, 2023: the letters spelled out', sub(cw, 'An invitation from', 'a gifct.org address', 'the Global Internet Forum')),
          ('ROW', 'Aug. 17, 2023: who made the review', sub(cw, 'A State writer', 'a paper', 'a paper made for USAID by NORC')),
          ('ROW', 'May 2024: an exchange with YouTube', sub(cw, 'conflict assessment', 'monitored YouTube', 'worked with YouTube')),
          ('STR', 'the struck handling line drawn', sub(cw, 'A State writer', 'on a paper', 'marked sensitive but unclassified, on a paper')),
          ('STR', 'the struck handling line quoted in REPRODUCE.md', lambda s: setattr(s, 'rep', s.rep + '\nmarked "SENSITIVE BUT UNCLASSIFIED"\n')),
          ('P', 'a platform its page does not print', sub('platform', 'TikTok', 'TikTok', 'Telegram'))]

    def p_moved(s):
        s.c['R10-YouTube'] = dict(s.c['R10-YouTube'], page='69')
    P += [('P', 'a platform mark set on a page that does not print it', p_moved),
          ('TOT', 'a total of platforms', sub('column', '', 'Named platform', 'Twitter 6, Meta 3')),
          ('TOT', 'a total of companies in words', sub('kicker', '', 'from', 'five companies, from')),
          ('CAU', 'a box beside the rows', add(element='c1.box99', kind='box', text='On the same pages', claims='K:mast')),
          ('CAU', 'a key', add(element='c1.key99', kind='key', text='Red: the centre', claims='K:mast')),
          ('CAU', 'a caution in the foot', sub('foot', '', 'Source:', 'No page shows a takedown. Source:')),
          ('LIM', 'Limits without the sentence on USAID writers', lim('In none of the rows does a USAID writer write to a company.', '')),
          ('LIM', 'a changed word in a quotation in Limits', lim('the autonomy of the monitoring team is protected', 'the autonomy of the monitoring team is assured')),
          ('LIM', 'Limits without the call', lim('No page given shows that a call took place.', '')),
          ('LIM', 'Limits without what the number is not', lim('What the number is not.', '')),
          ('LIM', 'Limits without the words searched for being limited', lim('A page that speaks of USAID in other words was not found.', '')),
          ('LIM', 'Limits without the suggested list as the weakest row', lim('Aug. 30, 2021 is the weakest row: a suggested list.', '')),
          ('LIM', 'Limits without the hold of December 2021', lim("\"Yes, let's hold off for now.\"", 'a reply')),
          ('NAME', 'the name of the Twitter addressee', sub(cw, 'The GEC to a Twitter', 'a Twitter address', 'John Hughes of Twitter')),
          ('NAME', 'the foot without the line on names', sub('foot', '', "The writers' names are blacked out or not drawn: ", '')),
          ('SRC', 'the source called the USAID Files', sub('foot', '', 'State Department records', 'the USAID Files')),
          ('ORG', 'an organization named', sub(cw, 'sends a social media', 'sends', 'sends, with Internews,')),
          ('PR', 'a pronoun for a writer', sub(cw, 'sends a social media', 'sends', 'sends in her e-mail')),
          ('U', 'a row id drawn', sub(cw, 'weekly report', 'The GEC', 'R2: The GEC')),
          ('T', 'a wrong number printed on a page', sub('source', 'State3_Part_08', '0007202', '0007203')),
          ('T', 'a wrong page on a source line', sub('source', 'State3_Part_11', 'p. 108', 'p. 109')),
          ('S', 'a source line without a page its row stands on', sub('source', 'State2_Part_04', '212, 215 (STATE-2025-00009-0000273, ', '215 (')),
          ('D', 'a wrong date', sub('date', 'Feb. 1', 'Feb. 1,', 'Feb. 2,')),
          ('D', 'a wrong date, drawn and claimed alike', sub('date', 'March 7', 'March 7', 'March 8', 'D:R6')),
          ('D', 'a span of days cut to its first day', sub('date', 'Dec. 15', ' to 22', ''))]

    def p_order(s):
        a = [i for i, e in enumerate(s.el) if e['kind'] == 'date']
        s.el = s.el[:a[5]] + s.el[a[6]:a[7]] + s.el[a[5]:a[6]] + s.el[a[7]:]
    P += [('D', 'two rows out of order', p_order),
          ('N', 'a title not as its page prints it', sub('role', 'Foreign Affairs', 'Officer', 'Adviser')),
          ('KW', 'a changed word in a line of the card', sub(cw, 'conflict assessment', 'Its authors:', 'The authors:')),
          ('Q4', 'a quoted run in the card\'s own words', sub(cw, 'A State writer', 'a paper', 'a "debunking" paper')),
          ('ROW', 'Nov. 17, 2021: USAID attended', sub(cw, 'An invitation to', 'an addressee with a USAID office label', 'an addressee with a USAID office label, who attended')),
          ('ROW', 'Nov. 17, 2021: the discussion took place', sub(cw, 'An invitation to', 'among others.', 'among others; the discussion took place.')),
          ('ROW', 'Nov. 17, 2021: a name before the label', sub(cw, 'An invitation to', 'an addressee with', 'Shannon Raj, an addressee with')),
          ('ROW', 'Nov. 17, 2021: who sent it', sub(cw, 'An invitation to', 'An invitation to', 'An invitation from the GEC to')),
          ('ROW', 'April 28, 2023: the addressees came', sub(cw, 'A meta.com appointment', 'labels, among others:', 'labels, among others, who came:')),
          ('ROW', 'April 28, 2023: the meeting took place', sub(cw, 'A meta.com appointment', 'A meta.com appointment,', 'A meeting that took place,')),
          ('ROW', 'April 28, 2023: a name before the labels', sub(cw, 'A meta.com appointment', 'forwarded to addressees', 'forwarded to Jane Doe, addressees')),
          ('ROW', 'Aug. 30, 2021: someone was invited', sub(cw, ', on a page with four', 'four USAID entries.', 'four USAID entries, all invited.')),
          ('ROW', 'Aug. 30, 2021: someone came', sub(cw, ', on a page with four', 'four USAID entries.', 'four USAID entries who came.')),
          ('S', 'a row on an office label without the page of its basis', sub('source', 'State3_Part_03', ' · USAID label: State2_Part_15_pp_06250-06695.pdf, p. 321 (STATE-2025-00004-0003633)', '')),
          ('V', 'an element citing a claim that does not exist', lambda s: el(s, 'mast').__setitem__('claims', 'K:nowhere'))]
    return P


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--control', action='store_true')
    a = ap.parse_args()
    s0 = State()
    bad = check(s0)
    n = sum(len(v) for v in bad.values())
    if not a.control:
        for r in RULES:
            print(f'{r}: ' + ('ok' if not bad[r] else 'FAIL ' + '; '.join(bad[r][:4])))
        print(f'CHECK PASS {len(s0.el)} elements' if n == 0 else f'CHECK FAIL ({n} faults)')
        sys.exit(0 if n == 0 else 1)
    P = plants(); got = 0
    for rule, what, f in P:
        s = copy.deepcopy(s0); f(s)
        new = [x for x in check(s)[rule] if x not in bad[rule]]
        got += bool(new)
        print(f'{"reported" if new else "MISSED"} by {rule}: {what}' + (f' ({new[0][:110]})' if new else ''))
    print(f'CONTROL {"PASS" if got == len(P) else "FAIL"}: {got} of {len(P)} changes reported')
    sys.exit(0 if got == len(P) else 1)


if __name__ == '__main__':
    main()
