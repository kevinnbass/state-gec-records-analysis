# Reproducing the card set: Germany's AfD in the State Department's records on its Global Engagement Center

For an agent that has only this repository: this folder stands in it as `posted/afd_in_the_state_department_records_card_set/` and reads nothing outside itself.

## What the pictures show

| picture | what it shows |
|---|---|
| `afd_card_1_the_count.png` | 17 documents of the set name the AfD in their own text: by the year their pages print, whose documents they are, and cut 1 (p. 236 of Part 19, the "Interagency Reporting Summary") with the same words typeset |
| `afd_card_2_the_centers_own_words.png` | a Center e-mail of May 20, 2022 (Part 17 p. 60) and the joint report "Gendered Disinformation" with its footnote 17 (Part 14 p. 205) |
| `afd_card_3_a_contractors_draft_and_germanys_case.png` | a draft carried by a Center contractor's e-mail (Part 6 p. 65) and Germany's case contribution to the joint report (Part 16 p. 189) |
| `afd_card_4_studies_the_center_passed_on_or_cosponsored.png` | the outside report "Russian Influence Campaigns in German" (Part 5 pp. 71 and 90) and the RESOLVE Network study (Part 13 p. 349) |
| `afd_extra_the_summary_one_page_earlier.png` | the executive summary of the same interagency summary (Part 19 p. 235) |
| `afd_all_17_documents_1.png` to `_5.png` | every document of the count as a row, then the three not counted, apart, with the reason |

The words on the cards are the cells of `data/input/` (the record's tables and the cards' own tables), counts made from them, or the fixed labels of `build/card.py` (LABELS). The cuts are pictures of the page images; the words marked on them are the quotations of `data/quotes.tsv`.
Cut from the page images; lines re-broken to fit, no word changed: each printed line of a cut is drawn in one or more pieces, cut at a gap between words, so that the type stands at least 70 px a line on a 3000 px card. `layout.tsv` gives each piece's cut, its box inside the cut and its scale, and each wash and underline.

## The files

| file | address | sha256 of the file | pages used (images in pages/) |
|---|---|---|---|
| `State1_Part_05_pp_01841-02300.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State1_Part_05_pp_01841-02300.pdf | `3957751b782bc7cd4e8f59a717e6cd29f24f9dddcdf9aa88a7948badb02aca3a` | 71, 90 |
| `State1_Part_06_pp_02301-02760.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State1_Part_06_pp_02301-02760.pdf | `1144159f00d80a96cc5a493f70ff1a5026bebf2b6fbc2226460a23410ef3eadd` | 65 |
| `State1_Part_13_pp_05521-05980.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State1_Part_13_pp_05521-05980.pdf | `2683971f850bd4cf2e7c8559988a0ad3a3de87e8a4c2b35c29fd0467e7e58c77` | 348, 349 |
| `State1_Part_14_pp_05981-06440.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State1_Part_14_pp_05981-06440.pdf | `1f678ced5897b2bcb164a898cc137c2046e0372787b752cfddbdf9b3a4a5cb76` | 205 |
| `State1_Part_16_pp_06900-07358.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State1_Part_16_pp_06900-07358.pdf | `a9bedf82ba0e856810b2c634fe835d2e0e719317daad0eab96885320de0f74e3` | 189 |
| `State1_Part_17_pp_07359-07817.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State1_Part_17_pp_07359-07817.pdf | `03118cafbdf4ddcf89068a31523ed93af208a2258318849634fdb6265b4d434f` | 60 |
| `State1_Part_19_pp_08277-08735.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State1_Part_19_pp_08277-08735.pdf | `f2ae13a27e0776dd1f5b71317f8269e8acda94ce546e7d5fbfb372498b8dcd96` | 234, 235, 236 |

The files are among the State Department records released on Senator Rand Paul's Senate page.
`data/pages.tsv`: each page in `pages/`, with the number printed on it, the file's address and sha256, the image's sha256 and the file's own text of the page.
`data/DOCUMENTS.tsv`: the record of the documents that hold the party's name (20 documents and two rows that are not the party), one row each, with the column names_the_party_in_its_own_text that the count is made from.
`data/input/`: the tables the cards are drawn from. documents.tsv and passages.tsv are the record's DOCUMENTS.tsv and PASSAGES_final.tsv with some columns renamed (data/input/real_input_mapping.tsv) and the rows N1 and N2 left out; every value letter for letter (check_card.py c4). card.tsv, blocks.tsv, pieces.tsv, groups.tsv and lead_words.tsv are the cards' own tables.
`data/cuts/` and `data/CUTS.tsv`: the cuts of the page images, each with its file, page, box at 300 dpi and sha256.
`claims.tsv`: every string drawn, every count and every piece of a cut, with what it rests on; the quotations with their file and page. `elements.tsv`: every drawn string with its place, font and size and the claims it cites.

## From the released files to the pictures

```sh
curl -L -o State1_Part_19_pp_08277-08735.pdf https://www.paul.senate.gov/wp-content/uploads/2026/12/State1_Part_19_pp_08277-08735.pdf
sha256sum State1_Part_19_pp_08277-08735.pdf      # must equal the table above (the same for each file)
pdftoppm -r 300 -f 236 -l 236 -png State1_Part_19_pp_08277-08735.pdf State1_Part_19_p
sha256sum State1_Part_19_p-236.png                # must equal sha256_of_the_image in data/pages.tsv
python3 -I -B build/build_cards.py --out out      # draws the ten pictures from data/input and data/cuts
cd out && sha256sum -c ../build/EXPECTED.sha256   # the same bytes as the pictures in this folder
cd .. && python3 -I -B check_card.py              # the checks (CHECKS.md); --control plants a fault of each kind
```

The page images in `pages/` were made with `pdftoppm` (poppler 26.01.0) at 300 dpi. The cuts in `data/cuts/` were cut from 300 dpi renders of the same pages; four of them (Part 14 p. 205 footnote, Part 16 p. 189 both, Part 17 p. 60) are pixel for pixel the region of `pages/` that `data/CUTS.tsv` gives, the other seven stand within one pixel of it and differ only in the smoothing of the letters' edges (another render of the same page). The pictures are drawn from `data/cuts/`. The build needs Python 3 with Pillow and numpy (Pillow 12.1.1 and numpy were used); the fonts (Newsreader and Inter, SIL Open Font License) are in `build/fonts/`.
