# What check_card.py checks

- c1: every line of SHA256SUMS.txt holds.
- c2: the counts (counts.tsv and every drawn count) are made again from data/DOCUMENTS.tsv: the rows whose names_the_party_in_its_own_text is yes (a value neither yes nor "no" or "no: <reason>" stops the check), by year_for_count from the first year to the last and "no date printed", and by whose, grouped by the leading words of data/input/groups.tsv; the groups sum to the count (17).
- c3: every quotation of claims.tsv (kind quote) stands on its page in the file's own text of that page (data/pages.tsv; white space as one blank, curly marks folded); the pieces of one quotation (Qnn.1, Qnn.2 ...) stand in that order. Where the file's text doubles or misreads a word (its own reading of a page image: "Islamophobic lslamophobic", "AID AfD", "fur fiir"), the quotation is given in pieces and the words between them are read on the page images in pages/.
- c4: data/input/documents.tsv is data/DOCUMENTS.tsv letter for letter, columns renamed by data/input/real_input_mapping.tsv, and holds every row that is the party.
- c5: every drawn string (elements.tsv) stands in its source: a cell of data/input/, a fixed label of build/card.py, or a count.
- c6: every drawn quotation (kind quote) cites a quotation claim whose words hold it or are held in it.
- c7: every piece of a cut on a picture is the region of its cut (layout.tsv: box in the cut and scale) resized; outside the washes no pixel differs, and inside them no letter's pixel (the wash is a darken blend).
- c8: the sentence "No page shows anything about the party sent to a platform or asked of one." stands in LIMITS.md and on no picture, and every row of data/DOCUMENTS.tsv says "no page shows it".
- c9: every page image in pages/ has the sha256 that data/pages.tsv gives.

`--control` plants, each in a copy held in memory: a line of SHA256SUMS.txt that does not hold; a document not counted marked as counted; a word of a quotation changed; a word added to a cell of data/input/documents.tsv; a drawn string unlike its source; a drawn quotation whose words are in no claim; the platform sentence drawn; a page image's sha256 changed; a wash painted over the letters of a piece. Each is reported.

The rebuild: `python3 -I -B build/build_cards.py --out out` and `cd out && sha256sum -c ../build/EXPECTED.sha256` (REPRODUCE.md).
