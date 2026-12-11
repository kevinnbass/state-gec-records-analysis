# Reproducing the card on USAID and the State Department's Global Engagement Center, Nov. 15 to Dec. 22, 2021 (1 card)

For an agent that has only this repository: this folder stands in it as `posted/gec_usaid_platforms_card/`. The pack reads nothing outside itself. The page words
it quotes stand in `data/pages.tsv`; the section "The pages" says how to fetch each file from the Senate site and find each page.

## What the figure shows

State Department records on the Global Engagement Center (GEC), released on Senator Rand Paul's Senate page, five dated lines in the order of
the days the pages print, each a quotation in the pages' own words, with whose words it is (the GEC's, that is the State Department's, or
USAID's), the writer's title as the signature prints it (the names are blacked out on these pages), the file, the page and the number printed
on the page:
- Nov. 15, 2021: the GEC's Lead for Africa and the Middle East, to State's AF and USAID colleagues: the subject line "Flagging for AF and USAID:
  Facebook's Inaction on Ethiopia Hate Speech", and, from the e-mail itself, "It might inform AF’s call with Facebook today to take specific, deliberate action against a
  network that has been left untouched." (State3_Part_01, p. 429).
- Dec. 15, 2021: a USAID writer, Senior Digital Technology Advisor for Field Programs Division, starts a thread with the GEC: "Spinning off from
  our conversation on Ethiopia and starting a fresh thread here."; two of the four lines of its rough agenda, "Recent Content Moderation Issues"
  and "Process for Engaging Tech Platforms" (State2_Part_15, p. 322).
- Dec. 15, 2021: the GEC's Senior Advisor, Technology Engagement Team, in the same thread: "We have had regular ongoing engagements with major
  companies (Microsoft, Twitter, Facebook/Meta, Google/YouTube, etc.) since 2019" (State2_Part_15, p. 321).
- Dec. 22, 2021, the centre of the card, in large red type: a USAID writer under the same title, to the GEC: the writer was connected to two people,
  names blacked out, based on a conversation related to USAID/Ethiopia and "questions about how we elevate content moderation issues related to mis/dis/mal-information (MDM) to global technology
  platforms like Facebook, Twitter and YouTube." (State2_Part_15, pp. 317-318: the header of the e-mail closes p. 317).
- Dec. 22, 2021: the GEC's Program Lead, a contractor by the signature: "I plan on being part of the IDTT conversation on Jan. 4."; the thread's
  subject line, "Re: Brainstorm Session: How to Elevate Content Moderation Issues" (State2_Part_15, p. 317).
What the pages do not show, and that the meeting was put on hold, stand under "Limits"; the card does not draw them. Blue date boxes mark the GEC's words, grey and red USAID's. The card counts nothing and
says nothing follows from anything: the lines stand by date.

## Quotations, titles, and the card's own words

Every quotation is one of the quotations of the lead the card was drawn from, or a part of one (`data/lead_quotes.tsv`: the words as the lead
prints them, and as the page text prints them), and stands in the text of its page (`data/pages.tsv`). The drawn words are cut from the page text
itself, so a page's own curved marks stay as it prints them. Three lead quotations are drawn in part (`data/drawn_in_part.tsv`): the marking
"(SBU)" before the subject line of Nov. 15, and the agenda's own dash before each of its two lines; `check_figure.py`, rule W, proves that the
words drawn and the words left out give each lead quotation whole, in page order. `whose_words` in `elements.tsv`: `gec`, `usaid` or `thread`
(the subject line). The text layer of these pages runs some words together in places; every quotation drawn was read on the page image too.

Titles: `data/people.tsv`. No name is drawn and none is guessed: every writer's name is blacked out on these pages, and each writer is named by
the title its signature prints, with its page. The two USAID lines of Dec. 15 and Dec. 22 are signed with the same title; and the e-mail
of Dec. 22 says of the agenda of Dec. 15 "Here was the agenda that I drafted" (p. 318) and prints its four lines again: the pages give the two
lines one writer. The letters AF, MDM and IDTT are printed as the pages print them; the card glosses none,
but says the e-mail of Nov. 15 went to "State's AF" (it opens "State/AF and USAID colleagues"). Plain lines without quotation marks are the
card's own words: `data/card_words.tsv` gives what the page prints behind each.

## The pages

`data/pages.tsv` holds the seventeen pages the card's lines stand on or beside (three files): the file's name and its address on the Senate site,
the file's sha256, the page (counted from the first page of the PDF), the number printed at the foot of the page, and the page text (a JSON
string). To read a page in its file:

| file | address | sha256 of the file | pages (number printed) |
|---|---|---|---|
| `State2_Part_15_pp_06250-06695.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State2_Part_15_pp_06250-06695.pdf | `c560b879bcb598988d7a39dce998aec789d16932dca3d000b508a20aa43c5e3f` | 317 (STATE-2025-00004-0003629), 318 (STATE-2025-00004-0003630), 319 (STATE-2025-00004-0003631), 320 (STATE-2025-00004-0003632), 321 (STATE-2025-00004-0003633), 322 (STATE-2025-00004-0003634), 323 (STATE-2025-00004-0003635), 324 (STATE-2025-00004-0003636) |
| `State3_Part_01_pp_00001-00441.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_01_pp_00001-00441.pdf | `3ec743271e88295d64fbe64efe4c77bcba563fe5efbe64f2ea1a85dc1ae0ef6f` | 429 (STATE-2025-00004-0004187), 430 (STATE-2025-00004-0004188), 431 (STATE-2025-00004-0004189), 432 (STATE-2025-00004-0004190), 433 (STATE-2025-00004-0004191), 434 (STATE-2025-00004-0004192) |
| `State2_Part_09_pp_03574-04019.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State2_Part_09_pp_03574-04019.pdf | `2bf4375db424e27ecab0004d3dfea0d8dab017dcd887e60a267c6839a613dd7b` | 358 (STATE-2025-00004-0000211), 359 (STATE-2025-00004-0000212), 360 (STATE-2025-00004-0000213) |

```sh
curl -L -o State2_Part_15_pp_06250-06695.pdf https://www.paul.senate.gov/wp-content/uploads/2026/12/State2_Part_15_pp_06250-06695.pdf
sha256sum State2_Part_15_pp_06250-06695.pdf     # must equal the sha256 above
pdftotext -f 318 -l 318 -layout State2_Part_15_pp_06250-06695.pdf - | grep STATE-2025-00004-0003630
```

The number printed at the foot of each page (for example STATE-2025-00004-0003630) finds the page in any reader.

## Limits

- It is a question put to the GEC and a meeting being planned. No page of the thread shows that a meeting took place, that USAID raised anything with a
  platform, or what "content moderation issues" were meant. The same USAID e-mail asks to learn: "We'd love to learn from your private sector
  engagement approach and potentially collaborate on that engagement when we are working in the same places or on the same issues." (p. 318).
- The meeting was put on hold on Dec. 22, 2021. The GEC's Senior Advisor writes "I am departing the State Department on 1/7 to return to the
  private sector." and "Citing that, I'd suggest we hold unless you'd prefer to speak to my replacement on the dates proposed below?"; USAID's
  reply: "Yes, let's hold off for now." (State2_Part_15, p. 319). The card does not draw it.
- The hold is not the end of the thread. The card's red line and its line on Jan. 4 were written the same day, after the hold (State2_Part_15,
  pp. 317-319, in the order the pages give: each e-mail prints the earlier ones below it).
- The GEC limits what it does: "I help lead GEC engagements with the tech sector related only to GEC Mission set (disinformation and
  propaganda)." and "I'll note, at times, we do refer issues to GPA, DRL, S/CCI, and others when the content is not inclusive of disinformation
  and propaganda." (p. 321). The card draws neither sentence.
- The message of Nov. 15, 2021 is the GEC's, and the call it speaks of is State's (AF): USAID addresses receive it. Its subject, in its own words,
  is "calls for violence and promotion of armed conflict" in Ethiopia (p. 429).
- The interagency plan of November 2021 carries its own caution: "On the other, however, we do not want to further embolden Government of Ethiopia
  efforts to limit freedom of expression, particularly through the use of its controversial Hate Speech and Disinformation Proclamation, passed
  in March 2020" (State3_Part_01, p. 430). The plan is not drawn.
- No page says the Ethiopia message, the plan and the December thread are one matter. The tie the pages give is the USAID writer's own: "Spinning
  off from our conversation on Ethiopia and starting a fresh thread here." (p. 322) and "based on a conversation related to USAID/Ethiopia"
  (p. 318). In the file State2_Part_09 the thread, the Ethiopia message (p. 358) and the plan (pp. 359-360) stand one after another as separate
  documents; the message's attachment line names another file ("Facebook in Ethiopia.pdf").
- The search behind "No page of the thread shows that a meeting took place": the text of all 23,908 pages of the 54 State files and every page of the 459 USAID
  files was searched for "Brainstorm Session", "elevate content moderation", "Process for Engaging Tech Platforms" and "Information Domain Task
  Team" (controls: "Global Engagement Center" on 1,915 State pages, a made-up word on none). The first three stand only on the pages of this one
  thread (four State files carry it); no page found by these words reports the meeting of USAID and the GEC. Not searched under other words.
  This pack holds the pages of the card, not the whole set, so this search cannot be rerun from it.
- No line of the card's own says that USAID asked a platform to take anything down, that USAID pressed or flagged anything to a platform, that
  the meeting took place, or that the Ethiopia message and the December thread are one matter: `check_figure.py`, rule X.

## The picture

| file | build's name | sha256 | headline |
|---|---|---|---|
| `gec_usaid_platforms_card_01.png` | card-1.png | `ae6573df24b955b6a75f2c9464ecef3f41a540676d71360db8a83c270b245180` | A USAID question to the State Department: how to elevate content moderation issues to Facebook, Twitter and YouTube |

## Files

`elements.tsv`: every string drawn (42). `claims.tsv`: what each rests on (37). `data/`: the inputs (`pages.tsv` the page text;
`lead_quotes.tsv` the quotations the lines are drawn from; `quotes.tsv` every quotation drawn; `dates.tsv`; `people.tsv` the titles;
`card_words.tsv`; `drawn_in_part.tsv`; `cards.json` the specification). `build/`: the builder, its fonts, the browser capture, `INPUTS.tsv`,
`EXPECTED.sha256`. `check_figure.py`: checks every element. `RUN.txt`, `PACK.tsv`, `SHA256SUMS.txt`: the trial, the list of files, their sha256.

## Inputs

| input | sha256 |
|---|---|
| `data/cards.json` (this pack) | `8b569d738f552da463d05ad003b5aa35aaeb223ba17a1b43d3f18041465fa13e` |
| `data/pages.tsv` (this pack) | `89b9ef54d54685f222f24e1bbc6a031c8f061141aabe8186399c43dcc219f50c` |
| `data/lead_quotes.tsv` (this pack) | `bee030d719578d785e76ded24d985d20076c26eb4a0fb34541a9bc6ee22d787a` |
| `data/quotes.tsv` (this pack) | `971c0fb1edbb9deda5637ed5050217f80b51707e558b1fb88120816c04b93aec` |
| `data/dates.tsv` (this pack) | `52a63e16cf6ee0db0a0ab3b671632a18cc9802261494e28186ede78a3fb8f7b6` |
| `data/people.tsv` (this pack) | `d287eab258be11a341a7b6055983d6f9681a2639704c4bba02703f90f5eb8276` |
| `data/card_words.tsv` (this pack) | `a2fb6c8a612e7404c6b2a7f9c0a8047ae1266458672945595373dd0af551c0ed` |
| `data/drawn_in_part.tsv` (this pack) | `b4d24cad0a3beed2ba70575855cb4127efaf70ff28a39fcf0291a64667e1f9f2` |
| `build/build_cards.py` (this pack) | `e6fca777449064fe1364af449047a3b3c4c4d0eed60162a36e4800a95bfd632f` |
| `build/power_style.py` (this pack) | `5f22510a624210c0854bbe660d4113d4e8618fa879918650c77d32647cd263b8` |
| `build/capture_cards.py` (this pack) | `7517e1d69b4506dc505d3f081890117ac2b1776a8d7d64a948db6ca747608d7b` |

## Software

- Python 3 (tested: 3.14.4) with playwright 1.62.0; `check_figure.py` needs Python alone.
- Google Chrome 158.0.8127.88 (`--browser chrome`). HOME must be writable.
- Fonts of the Debian and Ubuntu packages `fonts-inter` and `fonts-noto-core`.

## The command

Set ANALYSIS (this repository) and OUT (a folder that does not exist yet), with a `python3` on PATH that has the packages above:

```sh
python3 -I -B "$ANALYSIS/posted/gec_usaid_platforms_card/build/build_cards.py" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/gec_usaid_platforms_card/build/EXPECTED.sha256")
cp "$OUT/cards/card-1.png" "$OUT/gec_usaid_platforms_card_01.png"
cmp "$OUT/cards/card-1.png" "$ANALYSIS/posted/gec_usaid_platforms_card/gec_usaid_platforms_card_01.png"
```

Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `20344c7d9ec993d633d33c9dee0c4c1bcdf7bcce1e502ed2d1e826e91244705f` |
| `$OUT/cards/elements.tsv` | `b56ed371473de29fc3c2542fb91bdbbd5ec15814f3a5d835f39d770976e3fa39` |
| `$OUT/cards/claims.tsv` | `86344bc9bc8936f3b2a505da0371dc67628b9fe00ae57a429032d8ef6fa349d4` |
| `$OUT/cards/card-1.png` | `ae6573df24b955b6a75f2c9464ecef3f41a540676d71360db8a83c270b245180` |

With another browser or font build the pixels may differ while the HTML, and so every string, stays the same: compare the HTML first.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/gec_usaid_platforms_card/check_figure.py"
python3 -I -B "$ANALYSIS/posted/gec_usaid_platforms_card/check_figure.py" --control
```

The first ends `CHECK PASS 42 elements`. The second plants 49 faults in memory, one at a time, each of which its own rule must report; it ends `CONTROL PASS: 49 of 49 changes reported`.

## What the trial showed

`RUN.txt`: the two blocks above run as written on a copy of this pack alone, placed at `posted/gec_usaid_platforms_card/` in an otherwise empty folder, without a network.
The fetch of the files from the Senate site ("The pages") was not part of the trial.
