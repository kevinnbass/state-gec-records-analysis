# Reproducing the card of two Global Engagement Center slides (p. 247 and p. 248)

For an agent that has only this repository: this folder stands in it as `posted/gec_technology_engagement_two_slides_card/` and reads nothing outside itself.

## What the card shows

Two slide pages of State Department records on the Global Engagement Center (GEC), as released on Senator Rand Paul's Senate page: p. 247,
"TE Outreach To Major Platforms", and p. 248, "TE's Four Year Strategy: Partners Supported". Each slide is a region of its page rendered at
300 dpi, placed unchanged. Above each slide a label names the slide, the file, the page and the number printed on it, and says where the date
stands: the run of twelve slides (pp. 237 to 248) opens on p. 237 with "GEC", "Technology Engagement Division (TE)" and "January 26, 2023".
The headline quotes the two slide heads. `gec_technology_engagement_two_slides_card_with_boxes.png` is the same card with boxes added: red round the list headed
"Funding recipients:" and yellow round the three places on p. 248 that print "USAID".

The name "Global Engagement Center" beside the letters "GEC" stands on p. 238, in a screenshot of a web page (`pages/State3_Part_01_p-238.png`).

## The file

| file | address | sha256 of the file | pages (number printed) |
|---|---|---|---|
| `State3_Part_01_pp_00001-00441.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_01_pp_00001-00441.pdf | `3ec743271e88295d64fbe64efe4c77bcba563fe5efbe64f2ea1a85dc1ae0ef6f` | 237 (STATE-2025-00004-0003995), 238 (STATE-2025-00004-0003996), 241 (STATE-2025-00004-0003999), 243 (STATE-2025-00004-0004001), 247 (STATE-2025-00004-0004005), 248 (STATE-2025-00004-0004006) |

`data/slides.tsv` gives the head of each of the twelve slide pages (pp. 237 to 248) and every line of pp. 241, 243, 244, 245, 247 and 248 as read.
`data/pages.tsv` gives, for each page whose image is in `pages/`, the words read by eye, the marking lines and the sha256 of the image.

## From the released file to the card

```sh
curl -L -o State3_Part_01_pp_00001-00441.pdf https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_01_pp_00001-00441.pdf
sha256sum State3_Part_01_pp_00001-00441.pdf      # must equal the sha256 above
for p in 237 238 241 243 247 248; do pdftoppm -r 300 -f $p -l $p -png State3_Part_01_pp_00001-00441.pdf State3_Part_01_p; done
sha256sum State3_Part_01_p-*.png                  # must equal sha256_of_the_image in data/pages.tsv
cp State3_Part_01_p-*.png pages/
python3 -I -B build/build_card.py --out out
cd out && sha256sum -c ../build/EXPECTED.sha256
```

The page images in `pages/` were made with `pdftoppm` (poppler 26.01.0) at 300 dpi and are byte for byte what that command writes. At 110 dpi
(`pdftoppm -r 110`) the same file gives the images whose sha256 `data/slides.tsv` lists for the other slides.

The builder needs Python 3 and Pillow (12.1.1 was used); the fonts (Liberation Sans, SIL Open Font License) are in `build/fonts/`.
Crop boxes (x0, y0, x1, y1 in pixels of the 300 dpi page; `data/crops.tsv` gives the sha256 of each crop's pixels): p. 247
[540, 676, 3455, 1560], p. 248 [570, 348, 3270, 1928]. Boxes of the second picture, on p. 248: the list headed "Funding recipients:" (list box) [2049, 1232, 2668, 1923]; "USAID" in the bullet "DOE, DHS, and USAID" (CPD Gaming) (word box) [1006, 1402, 1141, 1460]; "USAID" (Tech Challenges) (word box) [2124, 917, 2261, 974]; "USAID" (Synthetic Text Detector) (word box) [2797, 812, 2934, 869].

## Checks

`python3 -I -B check_figure.py` checks the card against the pages and the tables; `python3 -I -B check_figure.py --control` plants a fault of
each kind in a copy held in memory and shows that each is reported. CHECKS.md lists them.
