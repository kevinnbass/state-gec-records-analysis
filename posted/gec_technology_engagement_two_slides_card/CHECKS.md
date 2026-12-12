# Checks (`check_figure.py`)

Each check prints one line; the last line says how many failed. With `--control`, a planted fault of each kind is run and must be reported.

1. Pages: each image in `pages/` has the sha256 that `data/pages.tsv` gives. Plant: one byte of p. 247's image changed.
2. Crops: each slide on the card is, pixel for pixel, the region of its page that `data/card.json` names, at the place `elements.tsv` gives, and the region's pixels have the sha256 of `data/crops.tsv`. Plant: one pixel of the card changed.
3. The card with boxes: outside the box strokes (and the foot line, which says what was added) it equals the card pixel for pixel; each box lies on p. 248's slide; no pixel under a stroke is brighter than 110 in any channel on the card, so no letter is covered; the two kinds of box have two colours. Plants: one pixel changed outside the boxes; a box moved 12 pixels onto the letter before it.
4. Words: every run in double quotation marks in the card's strings stands among the words read by eye in `data/pages.tsv` (words or markings), the column and list heads and names of `data/names_on_the_two_slides.tsv`, or the head of p. 248 read as one line; every name is marked read with certainty; every page's `text_source` is the reading by eye. Plant: a quoted name on no page.
5. Numbers printed on the pages: each "STATE-2025-00004-..." number in a label is the number `data/pages.tsv` gives for that page. Plant: a number one off.
6. Counts: recounted from the names table, they equal `data/counts.tsv` (10 marks; 6, 17 and 8 bullets; 10 names under "Funding recipients:"; 3 bullets that print "USAID"), and the card with boxes has one list box and as many word boxes as bullets that print "USAID". Plant: a name left out of the table.
7. Size: both pictures are 3000 by 3000. Plant: a picture one pixel shorter.
