# Reproducing the card: the GEC's readout of its call with Twitter, Dec. 9, 2021

For an agent that has only this repository: this folder stands in it as `posted/gec_twitter_meeting_readout_dec_2021_card/` and reads nothing outside itself.

## What the card shows

A paper in the State Department records, "GEC & Twitter December 2021 Meeting Readout", with its date line "Thu Dec 9, 2021 4pm – 4:30pm Eastern Time - New York": the Global Engagement Center's
notes of a call with Twitter. The headline is one whole sentence of the paper (item 2 of `data/items.tsv`) under the lead-in "The GEC's
readout of its call with Twitter, Dec. 9, 2021:". The title and the date line stand on the card as printed. Six rows follow, items 4, 5, 6, 7,
10 and 13 of the paper in its own order, each by its first whole sentence in quotation marks, each headed "The GEC's readout:" because every
word of the paper is its writer's, and each with its page. The row of item 10 (a request for a briefing on Birdwatch) also draws item 12 whole,
the answer as the paper has it, under its own "The GEC's readout:". Some words are set in heavier, red type, which is this card's emphasis; none is
changed, dropped or reordered. Where the page is blacked out inside a sentence, the card draws a black bar.

## The file

| file | address | sha256 of the file | pages used (number printed) |
|---|---|---|---|
| `State2_Part_15_pp_06250-06695.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State2_Part_15_pp_06250-06695.pdf | `c560b879bcb598988d7a39dce998aec789d16932dca3d000b508a20aa43c5e3f` | 157 to 159 (STATE-2025-00004-0003469 to 0003471) |

The file is among the State Department records released on Senator Rand Paul's Senate page.
The paper stands in it twice, on pp. 157 to 159 and on pp. 153 to 155, line for line the same but for one name, which p. 154 prints in clear and p. 158 prints under black.
This folder is built from pp. 157 to 159 alone and holds no image and no text of pp. 153 to 155.

`data/items.tsv`: every item of the paper in its order, the heading lines included: its page(s), the numbers printed, every sentence as
read on the 300 dpi page image, what the first copy on pp. 153 to 155 shows, and the image it was read from with that image's sha256.
`data/pages.tsv`: each page in `pages/`, with the words as read, the file's own text, and the sha256 of the image.
`claims.tsv`: every string drawn on the card, with the item and page it rests on.

## From the released file to the card

```sh
curl -L -o State2_Part_15_pp_06250-06695.pdf https://www.paul.senate.gov/wp-content/uploads/2026/12/State2_Part_15_pp_06250-06695.pdf
sha256sum State2_Part_15_pp_06250-06695.pdf   # must equal the table above
pdftoppm -r 300 -f 157 -l 159 -png State2_Part_15_pp_06250-06695.pdf State2_Part_15_p
sha256sum State2_Part_15_p-*.png   # must equal sha256_of_the_image in data/pages.tsv
python3 -I -B build/build_card.py --out out
cd out && sha256sum -c ../build/EXPECTED.sha256
```

The page images in `pages/` were made with `pdftoppm` (poppler 26.01.0) at 300 dpi. The card places no picture of a page: every string on it
is set in type from `data/card.json`, and `check_card.py` ties each to `data/items.tsv`. The builder needs Python 3 and Pillow (12.1.1 was
used); the fonts (Liberation Sans, SIL Open Font License) are in `build/fonts/`.

## Checks

`python3 -I -B check_card.py` checks the card's strings against the tables; `python3 -I -B check_card.py --control` plants a fault of each
kind in a copy held in memory and shows that each is reported. CHECKS.md lists them.
