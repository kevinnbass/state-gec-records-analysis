# Reproducing the card: Twitter and the Global Engagement Center's Technology Engagement Team, July 14 to Sept. 16, 2021

For an agent that has only this repository: this folder stands in it as `posted/twitter_and_gec_technology_engagement_team_2021_thread_card/` and reads nothing outside itself.

## What the card shows

Six dated rows from e-mails between Twitter and the Technology Engagement Team of the State Department's Global Engagement Center: the
"Transparency Report" thread (July 14 to Sept. 16, 2021) and the e-mail "PRC narratives about Xinjiang - potentially inauthentic behavior"
(Sept. 10, 2021), oldest message first. Each row gives the day its message's own header prints, who wrote to whom (the office as that
message's own signature prints it), and one or two whole sentences of that message in quotation marks; some words are set in heavier, red
type, which is this card's emphasis; none is changed, dropped or reordered. The headline is item 1 of the numbered list in Twitter's e-mail
of July 14, 2021 (message M1), a whole line as printed.

## The files

| file | address | sha256 of the file | pages used (number printed) |
|---|---|---|---|
| `State3_Part_03_pp_00883-01323.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_03_pp_00883-01323.pdf | `15fc66079682f4e29b3699817c5654ec3e50d3c9626cdcf24b4b89b4efb617d0` | 139 to 141 (STATE-2025-00004-0004779 to 0004781), 213 to 215 (STATE-2025-00004-0004853 to 0004855) |
| `State3_Part_07_pp_02647-03087.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_07_pp_02647-03087.pdf | `4ac51ab30b08f0cb1f53b3fb0004e34da7f632a2b15fd4347cdeca58a2a84f55` | 228 (STATE-2025-00004-0006632) |
| `State3_Part_08_pp_03088-03528.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_08_pp_03088-03528.pdf | `8b65668f146b0d04cda93f1995c9ff5b2dd7ee9bb9488f49b94b0afc2373092f` | 269 and 270 (STATE-2025-00004-0007114 and 0007115) |

State3_Part_08 pp. 269 and 270 carry copies: message M4 under its own header (its +0000 time sets the order of the two Sept. 10 rows) and message M1. Their
images in `pages/` were made from that released file with `pdftoppm` (poppler 26.01.0) at 300 dpi; the sha256 of each image is in `data/pages.tsv`.
Page 270 is not a picture: the headline's line also stands in the file's own text on that page, so a reader can find it with pdftotext, with no
picture to read (`pdftotext -layout -f 270 -l 270 State3_Part_08_pp_03088-03528.pdf -`; the text is in `data/pages.tsv`, file_text_as_json_string).

`data/messages.tsv`: every message of the two threads on these pages and the automatic reply, oldest first: its page(s), the header as printed,
the day it prints, from, to and subject as printed, the signature block and where it stands, the office its own signature prints, every
sentence as read, and the image it was read from with that image's sha256. Pages 139 to 141 and 213 to 215 are pictures: the file has no
text for them beyond the markings, and every word was read by eye on the 300 dpi image.
`data/pages.tsv`: each page in `pages/`, with the words as read, the file's own text, and the sha256 of the image.
`claims.tsv`: every string drawn on the card, with the message, page and header it rests on.

## From the released files to the card

```sh
for f in State3_Part_03_pp_00883-01323.pdf State3_Part_07_pp_02647-03087.pdf State3_Part_08_pp_03088-03528.pdf; do
  curl -L -o $f https://www.paul.senate.gov/wp-content/uploads/2026/12/$f; done
sha256sum State3_Part_03_pp_00883-01323.pdf State3_Part_07_pp_02647-03087.pdf State3_Part_08_pp_03088-03528.pdf   # must equal the table above
pdftoppm -r 300 -f 139 -l 141 -png State3_Part_03_pp_00883-01323.pdf State3_Part_03_p
pdftoppm -r 300 -f 213 -l 215 -png State3_Part_03_pp_00883-01323.pdf State3_Part_03_p
pdftoppm -r 300 -f 228 -l 228 -png State3_Part_07_pp_02647-03087.pdf State3_Part_07_p
pdftoppm -r 300 -f 269 -l 270 -png State3_Part_08_pp_03088-03528.pdf State3_Part_08_p
sha256sum State3_Part_03_p-*.png State3_Part_07_p-*.png State3_Part_08_p-*.png   # must equal sha256_of_the_image in data/pages.tsv
pdftotext -layout -f 270 -l 270 State3_Part_08_pp_03088-03528.pdf -   # p. 270: the headline's line in the file's own text
python3 -I -B build/build_card.py --out out
cd out && sha256sum -c ../build/EXPECTED.sha256
```

The page images in `pages/` were made with `pdftoppm` (poppler 26.01.0) at 300 dpi and are byte for byte what those commands write. The card
places no picture of a page: every string on it is set in type from `data/card.json`, and `check_card.py` ties each to `data/messages.tsv`.
The builder needs Python 3 and Pillow (12.1.1 was used); the fonts (Liberation Sans, SIL Open Font License) are in `build/fonts/`.

## Checks

`python3 -I -B check_card.py` checks the card's strings against the tables; `python3 -I -B check_card.py --control` plants a fault of each
kind in a copy held in memory and shows that each is reported. CHECKS.md lists them.
