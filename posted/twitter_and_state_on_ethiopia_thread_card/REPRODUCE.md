# Reproducing the card: Twitter and the State Department on Ethiopia, Nov. 15 to Dec. 22, 2021

For an agent that has only this repository: this folder stands in it as `posted/twitter_and_state_on_ethiopia_thread_card/` and reads nothing outside itself.

## What the card shows

Six dated rows from one e-mail thread in State Department records ("Follow-up from USUN/W re: Ethiopia", later "GEC Follow-Up - T&S Team on
Ethiopia"), oldest message first. Each row gives the day its message's own header prints, who wrote to whom (a State Department writer's office
only where that message's own signature prints one), and one or two whole sentences of that message in quotation marks (the last row a whole
line of a list); some words are set in heavier, red type, which is this card's emphasis; none is changed, dropped or reordered. Apart from the rows, on its own ground, stands the invitation of p. 170 of the same file.
The headline is a run of Twitter's words of Nov. 15, 2021 (message 3).

## The files

| file | address | sha256 of the file | pages used (number printed) |
|---|---|---|---|
| `State3_Part_03_pp_00883-01323.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_03_pp_00883-01323.pdf | `15fc66079682f4e29b3699817c5654ec3e50d3c9626cdcf24b4b89b4efb617d0` | 170 (STATE-2025-00004-0004810), 185 to 193 (STATE-2025-00004-0004825 to 0004833) |
| `State3_Part_11_pp_04411-04851.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_11_pp_04411-04851.pdf | `78d715b28167273fdc0ddb2fc6dd4eac69747528221beff08cf22c48beba7dcd` | 186, 187 (STATE-2025-00004-0008354, 0008355) |
| `State2_Part_15_pp_06250-06695.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State2_Part_15_pp_06250-06695.pdf | `c560b879bcb598988d7a39dce998aec789d16932dca3d000b508a20aa43c5e3f` | 321 (STATE-2025-00004-0003633) |

`data/messages.tsv`: every message of the thread, oldest first: its page(s), the header as printed, the day it prints, from and to as printed,
the signature block and where it stands, the office its own signature prints, every sentence as read, and the image it was read from with
that image's sha256. Pages 185 to 192 are pictures: the file has no text for them, and every word was read by eye on the 300 dpi image.
`data/pages.tsv`: each page in `pages/`, with the words as read, the file's own text for the text pages, and the sha256 of the image.
`data/other_lines.tsv`: the invitation, the title lines of pp. 193 to 195 (the first row draws the title as p. 193 prints it), the two later text pages and the label line of p. 321.
`claims.tsv`: every string drawn on the card, with the message, page and header it rests on.

## From the released files to the card

```sh
for f in State3_Part_03_pp_00883-01323.pdf State3_Part_11_pp_04411-04851.pdf State2_Part_15_pp_06250-06695.pdf; do
  curl -L -o $f https://www.paul.senate.gov/wp-content/uploads/2026/12/$f; done
sha256sum State3_Part_03_pp_00883-01323.pdf State3_Part_11_pp_04411-04851.pdf State2_Part_15_pp_06250-06695.pdf   # must equal the table above
pdftoppm -r 300 -f 170 -l 170 -png State3_Part_03_pp_00883-01323.pdf State3_Part_03_p
pdftoppm -r 300 -f 185 -l 193 -png State3_Part_03_pp_00883-01323.pdf State3_Part_03_p
pdftoppm -r 300 -f 186 -l 187 -png State3_Part_11_pp_04411-04851.pdf State3_Part_11_p
pdftoppm -r 300 -f 321 -l 321 -png State2_Part_15_pp_06250-06695.pdf State2_Part_15_p
sha256sum State3_Part_03_p-*.png State3_Part_11_p-*.png State2_Part_15_p-*.png   # must equal sha256_of_the_image in data/pages.tsv
python3 -I -B build/build_card.py --out out
cd out && sha256sum -c ../build/EXPECTED.sha256
```

The page images in `pages/` were made with `pdftoppm` (poppler 26.01.0) at 300 dpi and are byte for byte what those commands write. The card
places no picture of a page: every string on it is set in type from `data/card.json`, and `check_card.py` ties each to `data/messages.tsv`.
The builder needs Python 3 and Pillow (12.1.1 was used); the fonts (Liberation Sans, SIL Open Font License) are in `build/fonts/`.

## Checks

`python3 -I -B check_card.py` checks the card's strings against the tables; `python3 -I -B check_card.py --control` plants a fault of each
kind in a copy held in memory and shows that each is reported. CHECKS.md lists them.
