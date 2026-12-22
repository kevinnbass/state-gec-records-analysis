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

What this search could not see, and what was done about it. The text layer of 5,147 of the 23,908 pages holds no words of its own:
4,651 pages (4,585 in the three sets and all 66 of the package) hold nothing beside the three marking lines and the page's number, and
496 more fewer than 40 other characters. Such a page is a picture: slides and e-mails saved as images are among them. The search above
did not see them (31 of them stand among the 973 pages of the units that were read).

On 2026-12-12, after the first two cards listed below were made, the embedded picture of every such page was hashed (4,873 pages embed one;
they are 2,128 distinct pictures, because the same thread or paper stands in several files; 274 pages embed none) and every distinct
picture was sent for transcription by machine (Gemini Flash; five pages have no transcription: one the service declined, and four that are copies of one picture it refused, a magazine cover). The
transcriptions were searched for USAID as the text layer had been, and text layer and transcriptions were searched for nine office
labels in round brackets, such as "(DDI/DRG)", that these files print only before usaid.gov addresses, on pages where a name is blacked
out. This found three further matters that put USAID on a page with a named platform, each read on its page (Aug. 30, 2021; Nov. 17,
2021; April 28, 2023). The card of `posted/usaid_and_platforms_roster_card` first stood here with nine matters; it was not posted in
that form and now has twelve rows by the same rule (the nine-row form is in this repository's history). A transcription is a lead and no more: a line stands on a card only after it was read on the image of
its page. A page that speaks of USAID in other words was not found by any of these searches.

## What is here

| path | what |
|---|---|
| `SOURCE_FILES.tsv` | the 54 files: set, pages, length, sha256, address, the date the server gave, when fetched |
| [posted/slovak_think_tank_newsletter_on_kennedy_and_trump/](posted/slovak_think_tank_newsletter_on_kennedy_and_trump/) | one card: a newsletter of GLOBSEC, a think tank in Slovakia, sent to the State Department on Aug. 24, 2022, on the ban of Robert Kennedy Jr.'s group (State1_Part_14, pp. 55 to 57), beside its award of $749,233 (State3_Part_17, p. 206). The page has the award's rule against activities directed toward U.S. persons (p. 215) and the issue of May 2022 on Donald Trump and Twitter (State1_Part_02, p. 376). Its Limits say that no page shows that the award paid for the newsletter, or that anybody at the State Department asked for the ban |
| [posted/state_department_emails_on_jd_vance/](posted/state_department_emails_on_jd_vance/) | one card: two e-mails of Feb. 12, 2024 on JD Vance, a senator then and the Vice President now: "The man is a moron." (State1_Part_04, p. 204). The page has the e-mail they hang on (p. 205) and lines on conservatives, Elon Musk, Stephen Miller and Robert Kennedy Jr. (State1_Part_04, pp. 193 and 203; State1_Part_11, p. 433; State2_Part_01, p. 422). The names of the writers are blanked. Its Limits say that nobody knows who wrote the two lines, and that no line says which text of Vance is meant |
| [posted/gec_usaid_platforms_card/](posted/gec_usaid_platforms_card/) | one card: USAID and the Global Engagement Center, Nov. 15 to Dec. 22, 2021. `REPRODUCE.md` there says what it shows, what its pages do not say, how to rebuild the picture and how to check every element |
| [posted/usaid_and_platforms_roster_card/](posted/usaid_and_platforms_roster_card/) | one card: twelve matters in these records that put USAID on a page with a named platform, 2021 to 2024, one dated row each (two of the rows rest on a USAID office label and one on a list of suggested invitees, as its Limits say). `REPRODUCE.md` there says what it shows, what its pages do not say, how to rebuild the picture and how to check every element |
| [posted/gec_technology_engagement_two_slides_card/](posted/gec_technology_engagement_two_slides_card/) | one card that shows two slide pages as released: "TE Outreach To Major Platforms" (p. 247) and "TE's Four Year Strategy: Partners Supported" (p. 248) of State3_Part_01, cropped from the pages at 300 dpi and unchanged, and the same card with boxes added round the list headed "Funding recipients:" and the three places that print "USAID". These pages are pictures: the folder holds the page images and the words as read by eye. `REPRODUCE.md` and `LIMITS.md` there say what it shows, what the slides do not say, how to rebuild the pictures and how to check them |
| [posted/twitter_and_state_on_ethiopia_thread_card/](posted/twitter_and_state_on_ethiopia_thread_card/) | one card: six dated rows from one e-mail thread of Twitter and the State Department on Ethiopia, Nov. 15 to Dec. 22, 2021, oldest message first (State3_Part_03, pp. 185 to 192), and, set apart from the rows, an invitation sent Nov. 17, 2021 in the same file (p. 170) whose To line carries a USAID office label. The thread's pages are pictures: the folder holds the page images and every message of those pages as read by eye. `REPRODUCE.md` and `LIMITS.md` there say what it shows, what the pages do not show, how to rebuild the picture and how to check every string |
| [posted/twitter_and_gec_technology_engagement_team_2021_thread_card/](posted/twitter_and_gec_technology_engagement_team_2021_thread_card/) | one card: six dated rows from e-mails between Twitter and the Technology Engagement Team of the State Department's Global Engagement Center, July 14 to Sept. 16, 2021, oldest message first: the thread "Transparency Report" and one further e-mail of Sept. 10 under its own subject (State3_Part_03, pp. 139 to 141 and 213 to 215; a second copy of three of the messages at State3_Part_08, pp. 269 and 270). All of those pages but p. 270 are pictures: the folder holds the page images and every message as read by eye; p. 270 holds its words in the file's own text. USAID stands on none of the folder's nine pages (its Limits give the search). `REPRODUCE.md` and `LIMITS.md` there say what it shows, what the pages do not show, how to rebuild the picture and how to check every string |
| [posted/twitter_and_state_on_ethiopia_what_came_after_card/](posted/twitter_and_state_on_ethiopia_what_came_after_card/) | one card: five dated rows from State Department e-mails, Jan. 4 to Feb. 1, 2022, oldest first, under the card's own sub-line "What came after the Ethiopia thread" (the thread of `posted/twitter_and_state_on_ethiopia_thread_card/`): four e-mails between State Department addresses and John Hughes of Twitter and, as row 3, two lines of one calendar acceptance (State3_Part_08, pp. 293, 294, 330 and 331; State3_Part_11, p. 37), and, set apart from the rows, two sentences of the last page of the report that the e-mail of Feb. 1 sends (State3_Part_08, p. 357), the second of which names USAID. Pages 294 and 37 are pictures: the folder holds the page images and every message as read by eye; the other four pages hold their words in the file's own text. The card does not say that the meeting of the calendar acceptance took place (its Limits say what no page shows). `REPRODUCE.md` and `LIMITS.md` there say what it shows, what the pages do not show, how to rebuild the picture and how to check every string |
| [posted/gec_twitter_meeting_readout_dec_2021_card/](posted/gec_twitter_meeting_readout_dec_2021_card/) | one card: a paper in these records titled "GEC & Twitter December 2021 Meeting Readout", the Global Engagement Center's own notes of a call with Twitter (its date line: "Thu Dec 9, 2021 4pm – 4:30pm Eastern Time - New York"; State2_Part_15, pp. 157 to 159; the same paper stands a second time on pp. 153 to 155). The headline is one whole sentence of the paper; six rows follow in the paper's own order, each the first whole sentence of an item, each headed "The GEC's readout:" because every word of the paper is its writer's, Twitter's remarks included; one row also draws the answer the paper gives to the request it quotes. The three pages hold their words in the file's own text. USAID stands on none of them. `REPRODUCE.md` and `LIMITS.md` there say what it shows, what the pages do not show, how to rebuild the picture and how to check every string |
| [posted/how_the_gec_twitter_channel_worked_flow_figure/](posted/how_the_gec_twitter_channel_worked_flow_figure/) | two pictures of one entry, drawn from e-mails between the State Department's Global Engagement Center and Twitter whose headers print days from Feb. 4, 2021 to July 11, 2022 (the figure prints the dates Jan. 20, 2021 to Oct. 27, 2022, which are its own choice: its Limits say first that the same kinds of message stand on pages dated before and after them). The count picture: three dated lines on the standing meetings; five bars over the 21 e-mails a State Department writer sent to Twitter, each sorted once by what the pages read show Twitter writing back (no answer on a page read 10; Twitter writes that it has passed it on, or will 8; that the flagged account was suspended 1; asks for the specific accounts 1; explains its labelling 1; the sorting is the figure's own); the two e-mails Twitter wrote first; and a strip of those 23 messages on the days their headers print. The threads picture: three threads of e-mails, each read left to right (the State Department's e-mail, Twitter's answer the same day, a later line of the same thread), one e-mail with no answer on a page read and two more e-mails that name a suspension. The count is of messages read on the pages; it is not a census of the records and the list is not complete. Pages: State3_Part_03, pp. 129, 215, 229, 251 to 253 and 289; State3_Part_05, p. 36; State3_Part_07, pp. 158, 159 and 191; State3_Part_11, pp. 144, 161, 173, 231, 232 and 312. Six of the 17 are pictures: the folder holds the page images and the words as read by eye; the others hold their words in the file's own text. USAID stands on none of the 17 pages (searched in the files' text and in the transcriptions of the six picture pages; the same search finds Twitter on 14 of them). `REPRODUCE.md` and `LIMITS.md` there say what the pictures show, what the pages do not show, how to rebuild both pictures and how to check every string |
| [posted/afd_in_the_state_department_records_card_set/](posted/afd_in_the_state_department_records_card_set/) | ten pictures of one entry on Germany's party AfD (Alternative for Germany) in these records: 17 documents name the party in their own text (copies of a document counted once; by the year their pages print: 2019 to 2024, two without a date). Four cards show cuts of the page images with whose words each is: an item of an "Interagency Reporting Summary" (reporting period 1 May 2021 to 1 July 2021), an e-mail of a Global Engagement Center Russia-team officer (May 20, 2022), a sentence and footnote 17 of the joint report "Gendered Disinformation" (15 July 2022), a contractor's draft, a case contributed by Germany's Federal Foreign Office, an outside report the Center passed on, and a study it co-sponsored; one more card shows the summary's executive summary; five list cards give every document as a row and, apart, three documents not counted, with the reason. No page shows anything about the party sent to a platform or asked of one, and the report GEC2021-EUR-595 named in the footnote is not in the set: `LIMITS.md` there. `REPRODUCE.md` there says what the pictures show, how to rebuild them and how to check every element |
| `POSTED.md` | whether and where each card was posted by the compiler |
| `LICENSE.md` | the licences |
| `MANIFEST.sha256` | the sha256 of every file of this repository but itself |

To check that the files are as listed: `sha256sum -c MANIFEST.sha256`.
