# State Department records on the Global Engagement Center: cards

Cards drawn from the State Department records that the "Reading Room" page of Senator Rand Paul's Senate site
(https://www.paul.senate.gov/readingroom/) released under the heading "State Department Records from Chairman Paul's Censorship
Investigation" (three parts, each dated December 3, 2026 on that page). A card is a picture of dated lines, each a quotation in the
page's own words, with whose words it is, the file, the page and the number printed on the page.

Compiled by Kevin Bass (@kevinnbass). Corrections are welcome as issues: name the card and the page.

## What the records are

As fetched on 2026-12-11: 53 PDF files in three sets (State1: 21 files, 9,653 pages; State2: 15 files, 6,695 pages; State3: 17 files,
7,494 pages), and one more file of 66 pages that the same page links under another heading, dated December 1, 2026: 54 files and 23,908
pages in all. `SOURCE_FILES.tsv` lists every file with its address on the Senate site, its length and its sha256. The files themselves
are not in this repository (about 4.2 GB); each card's folder holds the text of the pages it quotes and says how to fetch a file and find
a page in it.

The pages of the three sets are marked "U.S. DEPARTMENT OF STATE - PRODUCED TO HSGAC", "NOT FOR PUBLIC RELEASE" and "Released by Chairman
Rand Paul" and carry a number of the form STATE-2025-00004-0003630: of their 23,842 pages, the text layer of 22,848 holds all three
lines and that of 22,463 such a number. Many names in the e-mails are blacked out.

## What this repository is not

- It is not the "USAID Files" that usaid.gov posted. Those are read in two other repositories,
  https://github.com/kevinnbass/usaid-files-data and https://github.com/kevinnbass/usaid-files-analysis . This one is kept apart so that
  every picture in a repository rests on one source.
- The records were selected by those who produced and released them; the page that links them does not say what was left out. Nothing
  here is a share of the State Department's work, of the Global Engagement Center's work, or of USAID's, and nothing here says what the
  records are mostly about.
- A card shows what its pages print. It names no person whose name is blacked out, and each folder says under "Limits" what its pages do
  not say.

## How the pages were found

The text layer of every page was searched for "USAID" and the agency's full name: 1,212 pages. 473 of them are pages of USAID's public
Disinformation Primer, attached to e-mails, and were not read. The other 739 were grouped with the pages around them into 175 units; 48
units repeat an earlier unit's text. The remaining 127 units (973 pages, 665 of them pages that print USAID) were read twice,
independently, by an AI model, and the pages on which the two readings differed a third time. A line stands on a card only after it was
read on the image of its page.

What this search could not see. No text recognition was run for it. Of the 23,908 pages, the text layer of 4,651 (4,585 in the three sets
and all 66 of the package) holds nothing beside the three marking lines and the page's number, and that of 496 more holds fewer than 40
other characters. In a sample of every 40th of these 5,147 pages (128 pages), text recognition by machine found words on 102 (40
characters or more beside the marks): slides and e-mails saved as images are among them. The words of these pages were neither searched
nor read (31 of the pages stand among the 973 pages of the units that were read). A count on a card is therefore a count of what the
other 18,761 pages print, and it may rise: this holds for the "9 matters" of `posted/usaid_and_platforms_roster_card`. A page that speaks
of USAID without those words was not found either.

## What is here

| path | what |
|---|---|
| `SOURCE_FILES.tsv` | the 54 files: set, pages, length, sha256, address, the date the server gave, when fetched |
| `posted/gec_usaid_platforms_card/` | one card: USAID and the Global Engagement Center, Nov. 15 to Dec. 22, 2021. `REPRODUCE.md` there says what it shows, what its pages do not say, how to rebuild the picture and how to check every element |
| `posted/usaid_and_platforms_roster_card/` | one card: nine matters in these records that put USAID on a page with a named platform, 2021 to 2024, one dated row each. `REPRODUCE.md` there says what it shows, what its pages do not say, how to rebuild the picture and how to check every element |
| `POSTED.md` | whether and where each card was posted by the compiler |
| `LICENSE.md` | the licences |
| `MANIFEST.sha256` | the sha256 of every file of this repository but itself |

To check that the files are as listed: `sha256sum -c MANIFEST.sha256`.
