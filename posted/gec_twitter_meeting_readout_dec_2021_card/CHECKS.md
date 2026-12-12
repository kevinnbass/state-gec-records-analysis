# What check_card.py checks

- c1: every quotation of a row is one whole sentence of ONE item of `data/items.tsv` (the row's item, or the item the quotation names), word for word, spelled as printed (apostrophes and spaces folded).
- c3: every who-line of every row is "The GEC's readout:" and nothing else.
- c4: the page beside each row is its item's page(s).
- c5: the title and the date line drawn are items T and D of `data/items.tsv`, as printed.
- c6: the headline is "The GEC's readout of its call with Twitter, Dec. 9, 2021:" followed by one whole sentence of one item in quotation marks, and its day is the day of the date line.
- c7: the strings as drawn (`elements.tsv`, written by the builder) are the card's strings, and each row's strings name their item.
- c9: the rows, and the quotations within a row, stand in the paper's order.
- c10: no account name the paper prints stands in any string of the card, quotation or not; item 5 is drawn by its first sentence only; `data/pages.tsv` and `pages/` hold pp. 157 to 159 only; and, given `--names <file>` (one name a line), none of those names stands in any file of this folder.
- c11: every drawn string lies inside the card's margins, and no two drawn strings overlap.
- c12: no month and day, and no person's name, is broken across two drawn lines.

`--control` plants, each in a copy held in memory: a word dropped from a quotation; a slip of the page corrected; two items joined in one
quotation; a quotation of item 12 labelled as item 10; a who-line "Twitter said"; a wrong page; a title not as printed; the headline cut inside its sentence; a drawn string unlike the
card's string; two rows out of the paper's order; an account name of the paper in a string; item 5's second sentence drawn; a page of the first copy in the page table; a
string past the margin; two strings overlapping; a name broken across two lines. Each is reported.
