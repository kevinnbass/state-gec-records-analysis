# Reproducing the roster card on USAID and the platforms in the State Department's records, 2021 to 2024 (1 card)

For an agent that has only this repository: this folder stands in it as `posted/usaid_and_platforms_roster_card/`. The pack reads nothing outside itself. The page words
it quotes stand in `data/pages.tsv`; the section "The pages" says how to fetch each file from the Senate site and find each page.

## What the figure shows

State Department records on the Global Engagement Center (GEC), released on Senator Rand Paul's Senate page: twelve matters that put USAID on a
page with a named platform, one dated row each, in the order of the days the pages print. Each row says in plain words who writes to whom, quotes
one line whole (the row of Feb. 1, 2022 quotes two), names the platforms, and gives the file, the pages and the numbers printed on them; the rows of
Nov. 17, 2021 and April 28, 2023, where USAID stands only as an office label, also name the page that shows the label before usaid.gov addresses:
- Feb. 5, 2021. Whose words: the GEC's weekly report (writer not printed). "USAID's Democracy, Human Rights, and Governance Group (DRG) has agreed to help sponsor the GEC's U.S.-Africa Tech Challenge and to participate in the event's review panel." (State2_Part_04, p. 215). Platforms: Twitter.
- Aug. 30, 2021. Whose words: the e-mail that sends the list (the quoted To line on the same page prints its writer's address at atlanticcouncil.org). "Attached please find our suggested list of invitees." (State3_Part_10, p. 416). Platforms: Twitter.
- Nov. 15, 2021. Whose words: the GEC's Lead for Africa and the Middle East (the subject line). "Flagging for AF and USAID: Facebook's Inaction on Ethiopia Hate Speech" (State3_Part_01, p. 429). Platforms: Facebook.
- Nov. 17, 2021. Whose words: the subject line of the invitation (the sender blacked out). "USG/Twitter discussion" (State3_Part_03, p. 170). Platforms: Twitter.
- Dec. 15 to 22, 2021. Whose words: a USAID writer, Senior Digital Technology Advisor for Field Programs Division. "questions about how we elevate content moderation issues related to mis/dis/mal-information (MDM) to global technology platforms like Facebook, Twitter and YouTube." (State2_Part_15, p. 318). Platforms: Facebook, Twitter, YouTube.
- Feb. 1, 2022, the e-mail. Whose words: a GEC writer, Foreign Affairs Officer, to a Twitter address. "As you know, CARD, a local Ethiopian civil society organization, runs a social media monitoring project as part of its media literacy program and develops periodic reports." (State3_Part_08, p. 330).
- Feb. 1, 2022, the report (the centre of the card, red). Whose words: the report itself, in its acknowledgement. "The Project is supported by technical assistance and a sub-grant from the USAID." (State3_Part_08, p. 357). Platforms: Twitter.
- March 7, 2023. Whose words: a State writer, Public Diplomacy Officer for Strategic Communications, U.S. Embassy in Sudan. "Vida, Olga, thanks for your willingness to chat about fact checking and your work in Sudan." (State3_Part_11, p. 108). Platforms: Meta.
- April 10, 2023. Whose words: an invitation sent on behalf of a gifct.org address (the subject line). "Updated invitation: Blue Team Working Group Meeting #6 @ Wed Apr 12, 2023" (State3_Part_07, p. 236). Platforms: Meta, TikTok, Twitter, Microsoft, Discord.
- April 24 and 25, 2023. Whose words: a State writer, Policy Advisor - Digital Freedom. "As we understand, there are reports of incitement to violence along ethnic/tribal lines in Sudan relating to the current conflict there that are taking place on Twitter (as well as Meta platforms)." (State3_Part_15, p. 280). Platforms: Twitter, Meta.
- April 28, 2023. Whose words: the forwarding writer (blacked out), above the forwarded appointment from a meta.com address. "All, FYI on meeting next week with Meta on Bangladesh and South Asia. Further meeting details to come, thanks!" (State3_Part_11, p. 185). Platforms: Meta.
- Aug. 17, 2023. Whose words: a State writer, to GEC teams. "I have attached a report from USAID entitled "INTERVENTIONS TO COUNTER MISINFORMATION: LESSONS FROM THE GLOBAL NORTH AND APPLICATIONS TO THE GLOBAL SOUTH"." (State1_Part_12, p. 84). Platforms: Facebook, Instagram, Twitter, YouTube, WhatsApp.
- May 2024. Whose words: the assessment's authors. "To mitigate this challenge, the assessment team conducted limited social media monitoring on YouTube to better understand the types of manipulated content being shared" (State2_Part_08, p. 84). Platforms: YouTube.

A "matter" is one exchange, event or paper, however often the records print it. The number 12 is the number of rows.

## How the twelve were counted

The files hold 23,908 pages. Runs of pages around each page that prints USAID were read twice; in 17 runs both readings found USAID with a named
platform. The 17 runs are 11 matters: the records print some messages and papers more than once. Each matter's line was then read on the page image.
Two matters left the count: a GEC report that names a platform only because it quotes a tweet, and a USAID guide whose companies are a tool it uses
and a list of people to interview. The count then stood at nine, in 14 of the runs. The e-mail of Feb. 1, 2022 prints no USAID and stood in no run; it was found from the
acknowledgement page of the report it sends.

That first search reached only the 18,761 pages with a text layer. Every page was then given words to search: a machine transcription of every
picture page but five (5,142 of 5,147; one transcription per distinct picture, 2,128 pictures; the five are four copies of one picture, a magazine cover that the transcription service refused,
and one page it declined (State3_Part_17, p. 404); each was read on the image). The search was run again on all of it, for "USAID", "usaid.gov", the agency's full name, and nine
USAID office labels that these files print only before usaid.gov addresses (in round brackets, wherever an address follows in the same entry):
(DDI/DRG), (Sudan/OTI), (USAID/Sudan), (E&E/ECA), (CPS/OTI/OFC TRANSTN INTIATVES), (DDI/ITR), (CPS/OTI), (DCHA/DRG/HR) and (HCTM/OD). It found 69
transcribed pages that print USAID (25 distinct pictures) and 19 pages that carry only a label (10 distinct messages). Each was looked at; three
matters are rows: Aug. 30, 2021 (a list on a picture page), Nov. 17, 2021 and April 28, 2023 (office labels). The others print USAID with no platform
on the page, or a platform only in another item. Every page a new row rests on was read on its image before a word was drawn.

## Quotations, titles, platforms, and the card's own words

Every quotation is a line of `data/lead_quotes.tsv`, whole, cut from the page text in `data/pages.tsv`, and was read on the page image too.
`whose_words` in `elements.tsv` is a short code for whose words it is; `data/lead_quotes.tsv` spells it out. The quotation of Feb. 5, 2021 stands before
a list of partners whose last name the text layer misprints; that name is not drawn.

Titles: `data/people.tsv`. No writer's name is drawn: five writers are named by the title the signature prints, and the names the pages do print (two
Twitter staff among them) are not drawn. The quotation of March 7, 2023 opens on the first names of the two people it addresses, as the page prints it.

Platforms: `data/platforms.tsv` gives the words the page prints behind each mark. A mark is drawn only where the row's words, its addresses or the page
named on its source line show the platform. The card gives no totals: a platform named in a sentence and a company's address on an e-mail are different things.

Plain lines without quotation marks are the card's own words: `data/card_words.tsv` gives what the page prints behind each.

## The pages

`data/pages.tsv` holds the 26 pages the card and this file quote (11 files): the file's name and its address on the Senate site, the file's sha256, the page
(counted from the first page of the PDF), the number printed at the foot of the page, and the page text (a JSON string).

| file | address | sha256 of the file | pages (number printed) |
|---|---|---|---|
| `State2_Part_15_pp_06250-06695.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State2_Part_15_pp_06250-06695.pdf | `c560b879bcb598988d7a39dce998aec789d16932dca3d000b508a20aa43c5e3f` | 317 (STATE-2025-00004-0003629), 318 (STATE-2025-00004-0003630), 319 (STATE-2025-00004-0003631), 321 (STATE-2025-00004-0003633), 322 (STATE-2025-00004-0003634) |
| `State3_Part_01_pp_00001-00441.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_01_pp_00001-00441.pdf | `3ec743271e88295d64fbe64efe4c77bcba563fe5efbe64f2ea1a85dc1ae0ef6f` | 429 (STATE-2025-00004-0004187) |
| `State3_Part_08_pp_03088-03528.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_08_pp_03088-03528.pdf | `8b65668f146b0d04cda93f1995c9ff5b2dd7ee9bb9488f49b94b0afc2373092f` | 330 (STATE-2025-00004-0007175), 331 (STATE-2025-00004-0007176), 333 (STATE-2025-00004-0007178), 357 (STATE-2025-00004-0007202) |
| `State3_Part_11_pp_04411-04851.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_11_pp_04411-04851.pdf | `78d715b28167273fdc0ddb2fc6dd4eac69747528221beff08cf22c48beba7dcd` | 107 (STATE-2025-00004-0008275), 108 (STATE-2025-00004-0008276), 185 (STATE-2025-00004-0008353) |
| `State3_Part_15_pp_06175-06614.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_15_pp_06175-06614.pdf | `431d57aa30698a7e996e673d09f07fe9655f6ebf3699fda8758fb3fedb88a2d9` | 280 (STATE-2025-00004-0010212), 281 (STATE-2025-00004-0010213), 302 (STATE-2025-00004-0010234) |
| `State3_Part_07_pp_02647-03087.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_07_pp_02647-03087.pdf | `4ac51ab30b08f0cb1f53b3fb0004e34da7f632a2b15fd4347cdeca58a2a84f55` | 236 (STATE-2025-00004-0006640) |
| `State2_Part_04_pp_01342-01788.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State2_Part_04_pp_01342-01788.pdf | `76b6be45bdfa7e6cbca3a3a64232389bb24d52b4afd2a3743231ede9b2ec1b96` | 212 (STATE-2025-00009-0000273), 215 (STATE-2025-00009-0000276) |
| `State2_Part_08_pp_03128-03573.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State2_Part_08_pp_03128-03573.pdf | `4f298590f0cbf0a7eacc5eb9115d05592fbf464d9b7651c764e413b218c069ad` | 69 (STATE-2025-00010-0000895), 84 (STATE-2025-00010-0000910) |
| `State1_Part_12_pp_05061-05520.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State1_Part_12_pp_05061-05520.pdf | `df567ac3a3977351d60eddffe13c7fc004d9f673f07a2d2f5e63f7458a48be3f` | 84 (STATE-2025-00008-0006184), 130 (STATE-2025-00008-0006230) |
| `State3_Part_03_pp_00883-01323.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_03_pp_00883-01323.pdf | `15fc66079682f4e29b3699817c5654ec3e50d3c9626cdcf24b4b89b4efb617d0` | 170 (STATE-2025-00004-0004810) |
| `State3_Part_10_pp_03970-04410.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_10_pp_03970-04410.pdf | `eca99d847f9800b76931a562c6fcb9c3c55351caa48f3ce45937d11b7f46be94` | 416 (STATE-2025-00004-0008143), 422 (STATE-2025-00004-0008149) |

```sh
curl -L -o State3_Part_08_pp_03088-03528.pdf https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_08_pp_03088-03528.pdf
sha256sum State3_Part_08_pp_03088-03528.pdf     # must equal the sha256 above
pdftotext -f 357 -l 357 -layout State3_Part_08_pp_03088-03528.pdf - | grep STATE-2025-00004-0007202
```

The number printed at the foot of each page (for example STATE-2025-00004-0007202) finds the page in any reader.

One page of `data/pages.tsv` is a picture with no words in its text layer: State3_Part_10, p. 422, a page of a list. Its column `text_source` says
`read_by_eye_from_the_page_image`, and its text there holds the rows 225 to 230 of the list as read on the image (a blacked-out name as
`[blacked out]`), spelled as printed: row 230's title prints "Activisim". `pages/` holds the image of every page the rows added to the count rest on,
and of the two picture pages Limits quotes, rendered at 300 dpi from the released files (`data/page_images.tsv`):

| file | page | number printed | image | sha256 |
|---|---|---|---|---|
| `State3_Part_03_pp_00883-01323.pdf` | 170 | STATE-2025-00004-0004810 | `pages/State3_Part_03_p0170.png` | `adb5276d0c7411a08f96400e0bd03df52f3ac7b02610cff9afdefb602b8aacec` |
| `State2_Part_15_pp_06250-06695.pdf` | 321 | STATE-2025-00004-0003633 | `pages/State2_Part_15_p0321.png` | `1f947df292e5162d0830f6f5b37aaae5b4c3d0f5e7ef789875cfe16ea60f38cb` |
| `State3_Part_11_pp_04411-04851.pdf` | 185 | STATE-2025-00004-0008353 | `pages/State3_Part_11_p0185.png` | `6a51b4168de8ed96e005e49c2ab22fda094e477d3e91b37007ffafdeba1e92a7` |
| `State3_Part_15_pp_06175-06614.pdf` | 280 | STATE-2025-00004-0010212 | `pages/State3_Part_15_p0280.png` | `aba36a00f5a3fb4f0e33c6296e4577f47742667abd18020e4c5f89fb074651ed` |
| `State3_Part_10_pp_03970-04410.pdf` | 416 | STATE-2025-00004-0008143 | `pages/State3_Part_10_p0416.png` | `ef3212ef43d0d55653a02676057f64575c35084e0c6462a60832f7e34f4d6c46` |
| `State3_Part_10_pp_03970-04410.pdf` | 422 | STATE-2025-00004-0008149 | `pages/State3_Part_10_p0422.png` | `650b596966b155b18c6808e618b6f1afd78bea348cfdffe78c16bc25f25f91cc` |
| `State3_Part_15_pp_06175-06614.pdf` | 302 | STATE-2025-00004-0010234 | `pages/State3_Part_15_p0302.png` | `12fe2078300be0830053f1fa447d499b2e041a250f37d639b067f749ca083a8a` |
| `State3_Part_03_pp_00883-01323.pdf` | 9 | STATE-2025-00004-0004649 | `pages/State3_Part_03_p0009.png` | `25c35ce97421b9123bb4f6781a6b9af88ee2aa34e9ff201a8f4fa28cf2f704d6` |
| `State3_Part_03_pp_00883-01323.pdf` | 10 | STATE-2025-00004-0004650 | `pages/State3_Part_03_p0010.png` | `397b15b839dbb664b07db9123fc462b68888294745b5196d2fcbd77375deedd2` |


## Limits

- What the number is not. It counts matters whose pages print USAID, or a USAID office label, beside a platform's name. In none of the twelve does a page
  show a USAID writer writing to a company. The sender of Nov. 17, 2021 is blacked out; so is the writer who forwards the meeting of April 28, 2023; the quoted To line
  of Aug. 30, 2021 gives that writer an atlanticcouncil.org address.
- How the pages were searched: by script, each search with a control, over the text layer of 18,761 pages and a machine transcription of 5,142 of the
  5,147 picture pages (the section on how the twelve were counted). A page that speaks of USAID in other words was not found. A label outside the nine was not searched for.
  Pages found through a transcription were read on the image before anything was drawn from them.
- Aug. 30, 2021 is the weakest row: a suggested list. The e-mail says "Attached please find our suggested list of invitees." and "We’ve included nearly 300
  names to build out the list, but we are happy to trim it down however your team prefers." (State3_Part_10, p. 416). No page read shows that anyone on the list was
  invited or came. Of the list's pages, only p. 422 was read on the image. That page runs in alphabetical order of affiliation ("Trust & Safety Professional Association/Atlantic Council", "Twitter", "U.S. Agency for International Development"): Twitter's row stands next to USAID's rows by the alphabet.
- Nov. 17, 2021 and April 28, 2023 rest on office labels. USAID stands on those pages only as a label after a blacked-out name: "(CPS/OTI/OFC TRANSTN INTIATVES)"
  on Nov. 17, 2021, "(DDI/DRG)" twice and "(E&E/ECA)" on April 28, 2023. State2_Part_15, p. 321 and State3_Part_15, p. 280 print these labels before usaid.gov
  addresses. Nov. 17, 2021: the page does not say who sent the invitation, what the discussion was about, or that it took place, and prints no day for it.
  April 28, 2023: the To line holds three addressees with labels and, after them, further blacked-out stretches with no label; the appointment below the forward sets the meeting for May 3, 2023; no page read shows that the addressees came or that it took place.
- In none of the rows does a USAID writer write to a company. USAID and a platform stand on the same page in different ways: a company's address and a
  USAID address on one exchange (March 7, April 10 and April 24 and 25, 2023); a company named in an invitation's subject line or a forwarded appointment,
  with USAID office labels among the addressees (Nov. 17, 2021 and April 28, 2023); the GEC to a company about a report of a project USAID supports (Feb. 1, 2022);
  USAID and the GEC writing about platforms with no company on the page (Nov. 15 and Dec. 15 to 22, 2021); an event with a company and USAID both
  among the partners (Feb. 5, 2021); a suggested list of invitees (Aug. 30, 2021); and papers (Aug. 17, 2023 and May 2024).
- Feb. 1, 2022: the sender is the GEC, and no USAID address stands on the e-mail. Its subject line speaks of flagging the report, and no line asks for anything to be taken
  down. The GEC writer calls the report public: "This is a public report that can be shared broadly." (State3_Part_08, p. 331). The report says "the
  autonomy of the monitoring team is protected" (State3_Part_08, p. 333).
- Feb. 5, 2021: the GEC's report lists USAID and Twitter among the partners of one event and prints no sum for USAID.
- Nov. 15, 2021: the message is the GEC's; USAID addresses receive it, and the call with Facebook it mentions is State's.
- Dec. 15 to 22, 2021: a question to the GEC and a meeting being planned, which was put on hold: "Yes, let's hold off for now." (State2_Part_15, p. 319). No page of
  the thread shows a meeting or anything raised with a company.
- March 7, 2023: No page given shows that a call took place. On March 23 the embassy still asks for a time: "Are both of you available for a call sometime next week?"
  (State3_Part_11, p. 107). The thread opens on Jan. 30, 2023 with a GEC Technology Engagement writer: "the US Embassy received an inquiry from their Khartoum British
  Embassy counterparts as to what (if any) Meta-related fact checking efforts were ongoing in the area." A message of March 18, 2023 asks: "Any chance you’re
  available for a call sometime this week?" (State3_Part_03, pp. 10 and 9, picture pages read on the image, in `pages/`). No answer from Meta stands on the pages read.
- April 24 and 25, 2023: the writer is State's, on an issue raised by Human Rights Watch, and "wanted to flag this for you, see if you and your teams had
  seen/been made aware of anything along those lines yourselves" (State3_Part_15, p. 281). The page asks for no removal. A message of April 24, 2023 to a Meta
  addressee, with the same title in its signature and USAID office labels in its Cc line, says nearly the same sentence of Meta: "As we understand, there are
  reports of incitement to violence along ethnic/tribal lines in Sudan relating to the current conflict that are taking place on Meta platforms (as well as Twitter)."
  (State3_Part_15, p. 302).
- April 10, 2023: It is an invitation: nothing on the page says who attended. One USAID address stands in its To line; its other addresses are of
  governments, universities, organisations and private mail services as well as companies.
- Aug. 17, 2023: a paper, no exchange with a company. "A report from USAID" is the State writer's phrase. The review looks at studies of changes platforms made, and says: "We caution
  that there is insufficient evidence to definitely evaluate the effectiveness of platform alterations as a group" (State1_Part_12, p. 130).
- May 2024: the assessment of USAID/Côte d'Ivoire is monitoring of a platform, not an exchange with a company. Its team "faced important limitations to accessing WhatsApp and Facebook data" (State2_Part_08, p. 84).
- An exchange with a company that never prints USAID or one of the nine labels is outside the roster. The count rests on reading, not on a search that can be rerun from this pack, which holds
  the pages quoted and not the whole set. 55 pages were read a third time, and 11 runs on which the two readings gave no kind in common are not in the count.

## The picture

| file | build's name | sha256 | headline |
|---|---|---|---|
| `usaid_and_platforms_roster_card_01.png` | card-1.png | `bbb59f1f927b4b7ecdf11440b54fb597065c75404c48c2e38f3feb3bc2460221` | 12 matters in the State Department's records put USAID on a page with a named platform |

## Files

`elements.tsv`: every string drawn (91). `claims.tsv`: what each rests on (97). `data/`: the inputs (`pages.tsv` the page text;
`lead_quotes.tsv` the roster's lines; `quotes.tsv` the same words as drawn; `dates.tsv`; `people.tsv` the titles; `platforms.tsv`; `card_words.tsv`;
`cards.json` the specification; `page_images.tsv` the page images in `pages/`). `build/`: the builder, its fonts, the browser capture, `INPUTS.tsv`, `EXPECTED.sha256`. `check_figure.py`: checks
every element. `RUN.txt`, `PACK.tsv`, `SHA256SUMS.txt`: the trial, the list of files, their sha256.

## Inputs

| input | sha256 |
|---|---|
| `data/cards.json` (this pack) | `82d39c6b238326ded58a1125f815da17d827afa27f96545bfef7fddc54a46a82` |
| `data/pages.tsv` (this pack) | `027c1e8ae13cd2f4b8f1d517e9a7c2ca159cadd726276f699103d229b24b1416` |
| `data/lead_quotes.tsv` (this pack) | `3fd3f19bf73e134808859c1183ea07994f2ac48ea5ea67519d7666fa430ef588` |
| `data/quotes.tsv` (this pack) | `e328a8f57fbda6c2131b830b5c184798490d8605dcb7688157cddfa2454bfea7` |
| `data/dates.tsv` (this pack) | `4da80fd00b1b8023cb90f9abdb81fe499f25911a232552bc9491c2d8e69e2ae2` |
| `data/people.tsv` (this pack) | `9bac2f8ece304dcfde5a4fcaeb1179a435bdfef997714dca4352216d1073c874` |
| `data/platforms.tsv` (this pack) | `036b9efe8cc7448f1a4443e7abe97edada2820988464bb07c0b84531b782d1f0` |
| `data/card_words.tsv` (this pack) | `e73a109e47c7eda1fd3fc9dfc5cbc46a9b4c8798cade1fab7e572bc1cf7ac485` |
| `build/build_cards.py` (this pack) | `deb097e347f1f8df210b7a4d0dc786d4b37bfc36a0bb6e93996854faa0100ce9` |
| `build/power_style.py` (this pack) | `5f22510a624210c0854bbe660d4113d4e8618fa879918650c77d32647cd263b8` |
| `build/capture_cards.py` (this pack) | `7517e1d69b4506dc505d3f081890117ac2b1776a8d7d64a948db6ca747608d7b` |

## Software

- Python 3 (tested: 3.14.4) with playwright 1.62.0; `check_figure.py` needs Python alone.
- Google Chrome 158.0.8127.88 (`--browser chrome`). HOME must be writable.
- Fonts of the Debian and Ubuntu packages `fonts-inter` and `fonts-noto-core`.

## The command

Set ANALYSIS (this repository) and OUT (a folder that does not exist yet), with a `python3` on PATH that has the packages above:

```sh
python3 -I -B "$ANALYSIS/posted/usaid_and_platforms_roster_card/build/build_cards.py" --out "$OUT/cards" --png --browser chrome
(cd "$OUT" && sha256sum -c "$ANALYSIS/posted/usaid_and_platforms_roster_card/build/EXPECTED.sha256")
cp "$OUT/cards/card-1.png" "$OUT/usaid_and_platforms_roster_card_01.png"
cmp "$OUT/cards/card-1.png" "$ANALYSIS/posted/usaid_and_platforms_roster_card/usaid_and_platforms_roster_card_01.png"
```

Every line of this table must hold:

| file written | sha256 |
|---|---|
| `$OUT/cards/card-1.html` | `7e5ec35e7a1a2406e7b1bd2356a979584c487674be8f307268326dea6c1cd3fb` |
| `$OUT/cards/elements.tsv` | `a79184c88558fdc6a3936e2833997d0147b1a4deb01b6f73098d34c4065c366a` |
| `$OUT/cards/claims.tsv` | `a062ca4a7a6ada6d29b9b922f6f2ecdf7c423a50bde81a10f24e1e28dcb050de` |
| `$OUT/cards/card-1.png` | `bbb59f1f927b4b7ecdf11440b54fb597065c75404c48c2e38f3feb3bc2460221` |

With another browser or font build the pixels may differ while the HTML, and so every string, stays the same: compare the HTML first.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/usaid_and_platforms_roster_card/check_figure.py"
python3 -I -B "$ANALYSIS/posted/usaid_and_platforms_roster_card/check_figure.py" --control
```

The first ends `CHECK PASS 91 elements`. The second plants 74 faults in memory, one at a time, each of which its own rule must report; it ends `CONTROL PASS: 74 of 74 changes reported`.

## What the trial showed

`RUN.txt`: the two blocks above run as written on a copy of this pack alone, placed at `posted/usaid_and_platforms_roster_card/` in an otherwise empty folder, without a network.
The fetch of the files from the Senate site ("The pages") was not part of the trial.
