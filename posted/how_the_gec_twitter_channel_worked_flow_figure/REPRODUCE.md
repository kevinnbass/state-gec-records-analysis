# Reproducing the figure: how the channel worked, in their own e-mails (two pictures of one entry)

For an agent that has only this repository: this folder stands in it as `posted/how_the_gec_twitter_channel_worked_flow_figure/` and reads nothing outside itself.

## What the two pictures show

`how_the_gec_twitter_channel_worked_count.png`, the count picture: three lines on the standing meetings; five bars to one scale, one per class of what the pages
read show Twitter writing back to each of the 21 e-mails a State Department writer sent to Twitter (this figure's own sorting); the two
e-mails Twitter wrote first, each in its own words; and a strip of the 23 messages on the days their headers print, with the count in its
one form.

`how_the_gec_twitter_channel_worked_threads.png`, the threads picture: three threads of e-mails, each read left to right (the State Department's e-mail; Twitter's
answer the same day; a later line of the same thread), then the e-mail of May 10, 2021, which has no answer on a page read, then two more
e-mails that name a suspension. It carries no count.

Each quotation is a whole sentence of one message, a whole line of a list, or a run inside a sentence (`data/readings.tsv`, form), with the
day that message's own header prints, who wrote it (a State Department writer's office only as that message's own signature prints it) and
the file and page. Red type is this figure's emphasis; no word is changed, dropped or reordered inside a quotation. Messages dated
Jan. 20, 2021 to Oct. 27, 2022.

## The files

| file | address | sha256 of the file | pages used |
|---|---|---|---|
| `State3_Part_03_pp_00883-01323.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_03_pp_00883-01323.pdf | `15fc66079682f4e29b3699817c5654ec3e50d3c9626cdcf24b4b89b4efb617d0` | 129, 215, 229, 251, 252, 253, 289 |
| `State3_Part_05_pp_01765-02205.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_05_pp_01765-02205.pdf | `7f9dd8a6ec769aa8925ca416708cd37c62438f59203e0037312c540da133cbd6` | 36 |
| `State3_Part_07_pp_02647-03087.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_07_pp_02647-03087.pdf | `4ac51ab30b08f0cb1f53b3fb0004e34da7f632a2b15fd4347cdeca58a2a84f55` | 158, 159, 191 |
| `State3_Part_11_pp_04411-04851.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_11_pp_04411-04851.pdf | `78d715b28167273fdc0ddb2fc6dd4eac69747528221beff08cf22c48beba7dcd` | 144, 161, 173, 231, 232, 312 |

`data/pages.tsv`: each page in `pages/`, the number it prints, the words read on it, the sha256 of the image. `data/readings.tsv`: every
quotation drawn or quoted in LIMITS.md, as read by eye on its image and beside the ruled quotation table of these records (or its supplement),
with the header as printed, the day it prints and the signature's office. `data/counts_on_the_21.tsv`: the five bars, recounted by script
over the ruled table and set beside the ruled table's own numbers. `data/came_back_counts.tsv`: one row per message of the strip, the 21 with their bar,
the 2 marked as Twitter's own. `data/strip_days.tsv`: the strip's 23 days. `data/window_counts.tsv`: every dated message of the ruled table
by the day its header prints, before, inside and after the dates drawn. `data/count.json` and `data/threads.json`: the pictures' strings.
`count_elements.tsv` and `threads_elements.tsv`: every drawn string, bar, mark and arrow with its place. `claims.tsv`: every drawn string
with what it rests on.

## From the released files to the pictures

```sh
for f in State3_Part_03_pp_00883-01323.pdf State3_Part_05_pp_01765-02205.pdf State3_Part_07_pp_02647-03087.pdf State3_Part_11_pp_04411-04851.pdf; do curl -L -o $f https://www.paul.senate.gov/wp-content/uploads/2026/12/$f; done
sha256sum State3_Part_03_pp_00883-01323.pdf State3_Part_05_pp_01765-02205.pdf State3_Part_07_pp_02647-03087.pdf State3_Part_11_pp_04411-04851.pdf   # must equal the table above
pdftoppm -r 300 -f 129 -l 129 -png State3_Part_03_pp_00883-01323.pdf State3_Part_03_p129_
pdftoppm -r 300 -f 215 -l 215 -png State3_Part_03_pp_00883-01323.pdf State3_Part_03_p215_
pdftoppm -r 300 -f 229 -l 229 -png State3_Part_03_pp_00883-01323.pdf State3_Part_03_p229_
pdftoppm -r 300 -f 251 -l 251 -png State3_Part_03_pp_00883-01323.pdf State3_Part_03_p251_
pdftoppm -r 300 -f 252 -l 252 -png State3_Part_03_pp_00883-01323.pdf State3_Part_03_p252_
pdftoppm -r 300 -f 253 -l 253 -png State3_Part_03_pp_00883-01323.pdf State3_Part_03_p253_
pdftoppm -r 300 -f 289 -l 289 -png State3_Part_03_pp_00883-01323.pdf State3_Part_03_p289_
pdftoppm -r 300 -f 36 -l 36 -png State3_Part_05_pp_01765-02205.pdf State3_Part_05_p036_
pdftoppm -r 300 -f 158 -l 158 -png State3_Part_07_pp_02647-03087.pdf State3_Part_07_p158_
pdftoppm -r 300 -f 159 -l 159 -png State3_Part_07_pp_02647-03087.pdf State3_Part_07_p159_
pdftoppm -r 300 -f 191 -l 191 -png State3_Part_07_pp_02647-03087.pdf State3_Part_07_p191_
pdftoppm -r 300 -f 144 -l 144 -png State3_Part_11_pp_04411-04851.pdf State3_Part_11_p144_
pdftoppm -r 300 -f 161 -l 161 -png State3_Part_11_pp_04411-04851.pdf State3_Part_11_p161_
pdftoppm -r 300 -f 173 -l 173 -png State3_Part_11_pp_04411-04851.pdf State3_Part_11_p173_
pdftoppm -r 300 -f 231 -l 231 -png State3_Part_11_pp_04411-04851.pdf State3_Part_11_p231_
pdftoppm -r 300 -f 232 -l 232 -png State3_Part_11_pp_04411-04851.pdf State3_Part_11_p232_
pdftoppm -r 300 -f 312 -l 312 -png State3_Part_11_pp_04411-04851.pdf State3_Part_11_p312_
sha256sum *_p*_-*.png   # each must equal sha256_of_the_image in data/pages.tsv (pdftoppm adds the page number to each name)
python3 -I -B build/build_figures.py --out out
cd out && sha256sum -c ../build/EXPECTED.sha256
```

The builder writes `count.png` and `threads.png` (the two pictures under their short names) and their element tables. It places no picture
of a page: every string is set in type from `data/count.json` and `data/threads.json`. It needs Python 3 and Pillow; the fonts (Liberation
Sans, SIL Open Font License) are in `build/fonts/`.

## Checks

`python3 -I -B check_figure.py` checks both pictures' strings, bars and marks against the tables; `python3 -I -B check_figure.py --control`
plants a fault of each kind in a copy held in memory and shows that each is reported. CHECKS.md lists them.
