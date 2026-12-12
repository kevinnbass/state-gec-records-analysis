# Reproducing the card: Twitter and the State Department on Ethiopia, what came after, Jan. 4 to Feb. 1, 2022

For an agent that has only this repository: this folder stands in it as `posted/twitter_and_state_on_ethiopia_what_came_after_card/` and reads nothing outside itself.

## What the card shows

Five dated rows from State Department e-mails released on Senator Rand Paul's Senate page, oldest first. Each row gives the day its message's own
header prints, who wrote to whom (a State Department writer's office only where that message's own signature prints one; John Hughes's title only on
the row of Feb. 1 that is John Hughes's message, as the page prints it under the chain), and whole sentences of that message in quotation marks; row 3 gives two lines of one calendar acceptance
(the invitation's title and its "When" line). Some words are set in heavier, red type, which is this card's emphasis; none is changed, dropped or
reordered. The headline is a whole sentence of the message of row 4. Apart from the rows, on its own ground and joined to none, stand two sentences of
the last page of the report that the e-mail of Feb. 1 sends.

## The files

| file | address | sha256 of the file | pages used (number printed) |
|---|---|---|---|
| `State3_Part_08_pp_03088-03528.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_08_pp_03088-03528.pdf | `8b65668f146b0d04cda93f1995c9ff5b2dd7ee9bb9488f49b94b0afc2373092f` | 293, 294, 330, 331, 357 (STATE-2025-00004-0007138, 0007139, 0007175, 0007176, 0007202) |
| `State3_Part_11_pp_04411-04851.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_11_pp_04411-04851.pdf | `78d715b28167273fdc0ddb2fc6dd4eac69747528221beff08cf22c48beba7dcd` | 37 (STATE-2025-00004-0008205) |

`data/messages.tsv`: every message from Dec. 23, 2021 to Feb. 1, 2022 on the pages read, one row per copy: its page(s), the header as printed, the day
it prints, from and to as printed, the signature block and where it stands, the office its own signature prints, every sentence as read, the file's own
text beside it for text pages, and the image it was read from with that image's sha256 (column image_in_this_folder says whether the image is here).
`data/pages.tsv`: each page in `pages/`, what it prints, the file's own text for the text pages, and the sha256 of the image.
`claims.tsv`: every string drawn on the card, with the message, page and header it rests on. `elements.tsv`: every drawn line with its place and size.

## From the released files to the card

```sh
for f in State3_Part_08_pp_03088-03528.pdf State3_Part_11_pp_04411-04851.pdf; do
  curl -L -o $f https://www.paul.senate.gov/wp-content/uploads/2026/12/$f; done
sha256sum State3_Part_08_pp_03088-03528.pdf State3_Part_11_pp_04411-04851.pdf   # must equal the table above
pdftoppm -r 300 -f 293 -l 294 -png State3_Part_08_pp_03088-03528.pdf State3_Part_08_p
pdftoppm -r 300 -f 330 -l 331 -png State3_Part_08_pp_03088-03528.pdf State3_Part_08_p
pdftoppm -r 300 -f 357 -l 357 -png State3_Part_08_pp_03088-03528.pdf State3_Part_08_p
pdftoppm -r 300 -f 37 -l 37 -png State3_Part_11_pp_04411-04851.pdf State3_Part_11_p
sha256sum State3_Part_08_p-*.png State3_Part_11_p-*.png   # must equal sha256_of_the_image in data/pages.tsv
python3 -I -B build/build_card.py --out out
cd out && sha256sum -c ../build/EXPECTED.sha256
```

The page images in `pages/` were made with `pdftoppm` (poppler 26.01.0) at 300 dpi. The card places no picture of a page: every string on it is set in
type from `data/card.json`, and `check_card.py` ties each to `data/messages.tsv`. The builder needs Python 3 and Pillow (12.1.1 was used); the fonts
(Liberation Sans, SIL Open Font License) are in `build/fonts/`.

## Checks

`python3 -I -B check_card.py` checks the card's strings against the tables; `python3 -I -B check_card.py --control` plants a fault of each kind in a copy
held in memory and shows that each is reported. CHECKS.md lists them.
