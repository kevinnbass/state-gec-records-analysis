#!/usr/bin/env python3
"""build_cards.py --out <folder>: redraws the ten pictures of this folder from its own data, with one command.

  python3 -I -B build/build_cards.py --out out
  cd out && sha256sum -c ../build/EXPECTED.sha256

Reads data/input/ (the tables the cards are drawn from) and data/cuts/ (the cuts of the page images); writes into <folder> the ten
pictures under their names in this folder, and the tables elements.tsv (every drawn string with its source, font, size and box),
layout.tsv (every mark: every piece of a cut with its box inside the cut and its scale, every wash and underline), counts.tsv and
cards.tsv. Needs Python 3 with Pillow and numpy; the fonts are in build/fonts/."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import afd_cards  # noqa: E402

NAMES = {1: 'afd_card_1_the_count.png', 2: 'afd_card_2_the_centers_own_words.png',
         3: 'afd_card_3_a_contractors_draft_and_germanys_case.png', 4: 'afd_card_4_studies_the_center_passed_on_or_cosponsored.png',
         5: 'afd_extra_the_summary_one_page_earlier.png', 6: 'afd_all_17_documents_1.png', 7: 'afd_all_17_documents_2.png',
         8: 'afd_all_17_documents_3.png', 9: 'afd_all_17_documents_4.png', 10: 'afd_all_17_documents_5.png'}


def main(argv):
    if len(argv) != 3 or argv[1] != '--out':
        print(__doc__); return 2
    out = os.path.abspath(argv[2])
    os.makedirs(out, exist_ok=True)
    rc = afd_cards.main(['afd_cards.py', os.path.join(ROOT, 'data', 'input'), out, os.path.join(ROOT, 'data', 'cuts')])
    if rc:
        return rc
    for n, name in NAMES.items():   # card_<n>.png renamed to its name in this folder
        os.replace(os.path.join(out, f'card_{n}.png'), os.path.join(out, name))
    print('wrote', len(NAMES), 'pictures to', out)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
