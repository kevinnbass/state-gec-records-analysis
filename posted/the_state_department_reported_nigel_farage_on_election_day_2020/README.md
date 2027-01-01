# A State Department contractor reported Nigel Farage on Election Day 2020

**At noon on Election Day, November 3, 2020, a contractor of the State Department's Global Engagement Center filed a report on Nigel Farage with a Stanford-led election project. The reason was a video in which Farage called Black Lives Matter "a Marxist organization that wants to overthrow capitalism". The State Department's file holds 21 reports by this contractor. 16 of the titles name Russian outlets, a Russian official or pro-Russian accounts. In five of the 21, the contractor wrote that they could not look any further because of the Privacy Act or a tie to U.S. persons, and filed the report. The report on Farage, who is British, is not one of those five.**

The Global Engagement Center was the State Department's office against foreign propaganda. The project was the Election Integrity Partnership. It passed some reports on to the platforms, and the platforms decided what to do.

![The title of the report on Nigel Farage and the reason it gives: misrepresents BLM movement and could incite people](CARD.png)

| Day | What happened | Record |
|---|---|---|
| July 28, 2020 | The office asks Twitter for data and writes that its authorities "prohibit monitoring, collecting, or analyzing US-based social media activity or US persons" | State1 Part 1, PDF pages 94 and 95 |
| October 22 and 23, 2020 | The contractor offers tips on foreign disinformation, and Stanford offers a login | State1 Part 2, page 58 |
| October 27, 2020 | The contractor plans to work on it "nearly full time" from Thursday to November 4 | State1 Part 2, page 55 |
| November 1, 2020, 10:20 PM | Report on nine Twitter posts about edited Zoom calls, with "due to potential nexuses with U.S. persons, I am unable to investigate the tweets or videos further" | State1 Part 14, pages 311 and 312 |
| November 2, 2020 | The contractor to colleagues: "Great news!" Stanford will write about the report, and Twitter and TikTok have taken "quick action". In the evening 9 of 13 Twitter posts in the report are marked Removed | State2 Part 3, pages 342 to 346 |
| November 3, 2020, 12:27 AM | Report on a tweet from Aubrey Huff's account, with "Due to Privacy Act restrictions, I am unable to investigate this further" | State1 Part 14, page 326 |
| November 3, 2020, 12:00 PM | Report on Nigel Farage | State1 Part 14, pages 327 and 328 |
| July 1, 2021 | The contractor tells colleagues about Stanford's ticket system "as GEC works to establish a similar system" | State1 Part 8, page 286 |
| March 7, 2025 | An employee of the successor office: "a few hours of work by a junior staffer" | State1 Part 3, page 404 |

![The Huff report: Due to Privacy Act restrictions, I am unable to investigate this further](CARD_2.png)

## Tables
- `tables/1_the_21_reports.tsv`: every title, whether it names Russia, and the sentence on a limit with its page.
- `tables/2_every_quotation_and_its_page.tsv`: 17 quotations with page and address.
- `tables/3_numbers_of_the_post.tsv`: the numbers.

`sources.tsv` has the address, the day the source was opened and its checksum. `sources/` has what the tables are made from.

## How to check
Open the PDF named in the table at the page named there; many pages are pictures without searchable text. `python3 build/count.py --check` makes the tables again and stops on any changed number. `python3 build/draw.py` draws the cards (needs Pillow).

## What speaks against it
- Most reports were about Russia: 16 of 21 titles.
- The contractor wrote that they came upon the Huff tweet "in passing while looking for foreign amplification of election violence narratives".
- The record doesn't say what became of the Farage report. It stands at "awaiting review".
- Under the Huff report the page notes: "Deemed duplicate by EIP and resolved as deleted" (State1 Part 14, PDF page 326). The page doesn't say whether the ticket or the tweet was deleted. Stanford's own ticket on the tweet, EIP-600, called the brick story identical to debunked ones and recommended "immediate review". Twitter "received and reviewed"; that ticket notes no removal.
- Of the five reports with a limit, only the one on the Zoom calls is shown going to the platforms as the State Department's own ticket.
- In October 2023 the Fifth Circuit found "no indication that State Department officials flagged specific content for censorship".
- A leader of the Stanford project, Renée DiResta, writes that State Department lawyers had approved the work and that the tickets were overwhelmingly about foreign outlets (Lawfare, August 31, 2026).
- The employee who wrote of "a few hours" called their own part "tangential". "Nearly full time" was a plan.

More in `LIMITS.md`.

## Told before
Reclaim The Net (December 7, 2026) told of the login and of four of the five reports with a limit. Restore the First (December 5, 2026) told of the 21 reports. Senator Rand Paul released the records on December 1 and 3, 2026.
