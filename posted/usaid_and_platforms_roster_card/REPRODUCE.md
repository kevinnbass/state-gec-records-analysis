# Reproducing the roster card on USAID and the platforms in the State Department's records, 2021 to 2024 (1 card)

For an agent that has only this repository: this folder stands in it as `posted/usaid_and_platforms_roster_card/`. The pack reads nothing outside itself. The page words
it quotes stand in `data/pages.tsv`; the section "The pages" says how to fetch each file from the Senate site and find each page.

## What the figure shows

State Department records on the Global Engagement Center (GEC), released on Senator Rand Paul's Senate page: nine matters that put USAID on a
page with a named platform, one dated row each, in the order of the days the pages print. Each row says in plain words who writes to whom, quotes
one line whole (the row of Feb. 1, 2022 quotes two), names the platforms, and gives the file, the pages and the numbers printed on them:
- Feb. 5, 2021. Whose words: the GEC's weekly report (writer not printed). "USAID's Democracy, Human Rights, and Governance Group (DRG) has agreed to help sponsor the GEC's U.S.-Africa Tech Challenge and to participate in the event's review panel." (State2_Part_04, p. 215). Platforms: Twitter.
- Nov. 15, 2021. Whose words: the GEC's Lead for Africa and the Middle East (the subject line). "Flagging for AF and USAID: Facebook's Inaction on Ethiopia Hate Speech" (State3_Part_01, p. 429). Platforms: Facebook.
- Dec. 15 to 22, 2021. Whose words: a USAID writer, Senior Digital Technology Advisor for Field Programs Division. "questions about how we elevate content moderation issues related to mis/dis/mal-information (MDM) to global technology platforms like Facebook, Twitter and YouTube." (State2_Part_15, p. 318). Platforms: Facebook, Twitter, YouTube.
- Feb. 1, 2022, the e-mail. Whose words: a GEC writer, Foreign Affairs Officer, to a Twitter address. "As you know, CARD, a local Ethiopian civil society organization, runs a social media monitoring project as part of its media literacy program and develops periodic reports." (State3_Part_08, p. 330).
- Feb. 1, 2022, the report (the centre of the card, red). Whose words: the report itself, in its acknowledgement. "The Project is supported by technical assistance and a sub-grant from the USAID." (State3_Part_08, p. 357). Platforms: Twitter.
- March 7, 2023. Whose words: a State writer, Public Diplomacy Officer for Strategic Communications, U.S. Embassy in Sudan. "Vida, Olga, thanks for your willingness to chat about fact checking and your work in Sudan." (State3_Part_11, p. 108). Platforms: Meta.
- April 10, 2023. Whose words: an invitation sent on behalf of a gifct.org address (the subject line). "Updated invitation: Blue Team Working Group Meeting #6 @ Wed Apr 12, 2023" (State3_Part_07, p. 236). Platforms: Meta, TikTok, Twitter, Microsoft, Discord.
- April 24 and 25, 2023. Whose words: a State writer, Policy Advisor - Digital Freedom. "As we understand, there are reports of incitement to violence along ethnic/tribal lines in Sudan relating to the current conflict there that are taking place on Twitter (as well as Meta platforms)." (State3_Part_15, p. 280). Platforms: Twitter, Meta.
- Aug. 17, 2023. Whose words: a State writer, to GEC teams. "I have attached a report from USAID entitled "INTERVENTIONS TO COUNTER MISINFORMATION: LESSONS FROM THE GLOBAL NORTH AND APPLICATIONS TO THE GLOBAL SOUTH"." (State1_Part_12, p. 84). Platforms: Facebook, Instagram, Twitter, YouTube, WhatsApp.
- May 2024. Whose words: the assessment's authors. "To mitigate this challenge, the assessment team conducted limited social media monitoring on YouTube to better understand the types of manipulated content being shared" (State2_Part_08, p. 84). Platforms: YouTube.

A "matter" is one exchange, event or paper, however often the records print it. The number 9 is the number of rows.

## How the nine were counted

The files hold 23,908 pages. Runs of pages around each page that prints USAID were read twice; in 17 runs both readings found USAID with a named
platform. The 17 runs are 11 matters: the records print some messages and papers more than once. Each matter's line was then read on the page image.
Two matters left the count: a GEC report that names a platform only because it quotes a tweet, and a USAID guide whose companies are a tool it uses
and a list of people to interview. Nine matters remain, in 14 of the runs. The e-mail of Feb. 1, 2022 prints no USAID and stood in no run; it was found from the
acknowledgement page of the report it sends.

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

`data/pages.tsv` holds the 20 pages the card and this file quote (9 files): the file's name and its address on the Senate site, the file's sha256, the page
(counted from the first page of the PDF), the number printed at the foot of the page, and the page text (a JSON string).

| file | address | sha256 of the file | pages (number printed) |
|---|---|---|---|
| `State2_Part_15_pp_06250-06695.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State2_Part_15_pp_06250-06695.pdf | `c560b879bcb598988d7a39dce998aec789d16932dca3d000b508a20aa43c5e3f` | 317 (STATE-2025-00004-0003629), 318 (STATE-2025-00004-0003630), 319 (STATE-2025-00004-0003631), 322 (STATE-2025-00004-0003634) |
| `State3_Part_01_pp_00001-00441.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_01_pp_00001-00441.pdf | `3ec743271e88295d64fbe64efe4c77bcba563fe5efbe64f2ea1a85dc1ae0ef6f` | 429 (STATE-2025-00004-0004187) |
| `State3_Part_08_pp_03088-03528.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_08_pp_03088-03528.pdf | `8b65668f146b0d04cda93f1995c9ff5b2dd7ee9bb9488f49b94b0afc2373092f` | 330 (STATE-2025-00004-0007175), 331 (STATE-2025-00004-0007176), 333 (STATE-2025-00004-0007178), 357 (STATE-2025-00004-0007202) |
| `State3_Part_11_pp_04411-04851.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_11_pp_04411-04851.pdf | `78d715b28167273fdc0ddb2fc6dd4eac69747528221beff08cf22c48beba7dcd` | 107 (STATE-2025-00004-0008275), 108 (STATE-2025-00004-0008276) |
| `State3_Part_15_pp_06175-06614.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_15_pp_06175-06614.pdf | `431d57aa30698a7e996e673d09f07fe9655f6ebf3699fda8758fb3fedb88a2d9` | 280 (STATE-2025-00004-0010212), 281 (STATE-2025-00004-0010213) |
| `State3_Part_07_pp_02647-03087.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_07_pp_02647-03087.pdf | `4ac51ab30b08f0cb1f53b3fb0004e34da7f632a2b15fd4347cdeca58a2a84f55` | 236 (STATE-2025-00004-0006640) |
| `State2_Part_04_pp_01342-01788.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State2_Part_04_pp_01342-01788.pdf | `76b6be45bdfa7e6cbca3a3a64232389bb24d52b4afd2a3743231ede9b2ec1b96` | 212 (STATE-2025-00009-0000273), 215 (STATE-2025-00009-0000276) |
| `State2_Part_08_pp_03128-03573.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State2_Part_08_pp_03128-03573.pdf | `4f298590f0cbf0a7eacc5eb9115d05592fbf464d9b7651c764e413b218c069ad` | 69 (STATE-2025-00010-0000895), 84 (STATE-2025-00010-0000910) |
| `State1_Part_12_pp_05061-05520.pdf` | https://www.paul.senate.gov/wp-content/uploads/2026/12/State1_Part_12_pp_05061-05520.pdf | `df567ac3a3977351d60eddffe13c7fc004d9f673f07a2d2f5e63f7458a48be3f` | 84 (STATE-2025-00008-0006184), 130 (STATE-2025-00008-0006230) |

```sh
curl -L -o State3_Part_08_pp_03088-03528.pdf https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_08_pp_03088-03528.pdf
sha256sum State3_Part_08_pp_03088-03528.pdf     # must equal the sha256 above
pdftotext -f 357 -l 357 -layout State3_Part_08_pp_03088-03528.pdf - | grep STATE-2025-00004-0007202
```

The number printed at the foot of each page (for example STATE-2025-00004-0007202) finds the page in any reader.

## Limits

- In none of the rows does a USAID writer write to a company. USAID and a platform stand on the same page in different ways: a company's address and a
  USAID address on one exchange (March 7, April 10 and April 24 and 25, 2023); the GEC to a company about a report of a project USAID supports (Feb. 1, 2022);
  USAID and the GEC writing about platforms with no company on the page (Nov. 15 and Dec. 15 to 22, 2021); an event with a company and USAID both
  among the partners (Feb. 5, 2021); and papers (Aug. 17, 2023 and May 2024).
- Feb. 1, 2022: the sender is the GEC, and no USAID address stands on the e-mail. Its subject line speaks of flagging the report, and no line asks for anything to be taken
  down. The GEC writer calls the report public: "This is a public report that can be shared broadly." (State3_Part_08, p. 331). The report says "the
  autonomy of the monitoring team is protected" (State3_Part_08, p. 333).
- Feb. 5, 2021: the GEC's report lists USAID and Twitter among the partners of one event and prints no sum for USAID.
- Nov. 15, 2021: the message is the GEC's; USAID addresses receive it, and the call with Facebook it mentions is State's.
- Dec. 15 to 22, 2021: a question to the GEC and a meeting being planned, which was put on hold: "Yes, let's hold off for now." (State2_Part_15, p. 319). No page of
  the thread shows a meeting or anything raised with a company.
- March 7, 2023: No page given shows that a call took place. On March 23 the embassy still asks for a time: "Are both of you available for a call sometime next week?"
  (State3_Part_11, p. 107).
- April 24 and 25, 2023: the writer is State's, on an issue raised by Human Rights Watch, and "wanted to flag this for you, see if you and your teams had
  seen/been made aware of anything along those lines yourselves" (State3_Part_15, p. 281). The page asks for no removal.
- April 10, 2023: It is an invitation: nothing on the page says who attended. One USAID address stands in its To line; its other addresses are of
  governments, universities, organisations and private mail services as well as companies.
- Aug. 17, 2023: a paper, no exchange with a company. "A report from USAID" is the State writer's phrase. The review looks at studies of changes platforms made, and says: "We caution
  that there is insufficient evidence to definitely evaluate the effectiveness of platform alterations as a group" (State1_Part_12, p. 130).
- May 2024: the assessment of USAID/Côte d'Ivoire is monitoring of a platform, not an exchange with a company. Its team "faced important limitations to accessing WhatsApp and Facebook data" (State2_Part_08, p. 84).
- An exchange with a company that never prints USAID is outside the roster. The count rests on reading, not on a search that can be rerun from this pack, which holds
  the pages quoted and not the whole set. 55 pages were read a third time, and 11 runs on which the two readings gave no kind in common are not in the count.

## The picture

| file | build's name | sha256 | headline |
|---|---|---|---|
| `usaid_and_platforms_roster_card_01.png` | card-1.png | `27f5656e8598f85e0d89cfe73f16f85968f562bda18d4cdffeb3a71e7299169c` | 9 matters in the State Department's records put USAID on a page with a named platform |

## Files

`elements.tsv`: every string drawn (74). `claims.tsv`: what each rests on (79). `data/`: the inputs (`pages.tsv` the page text;
`lead_quotes.tsv` the roster's lines; `quotes.tsv` the same words as drawn; `dates.tsv`; `people.tsv` the titles; `platforms.tsv`; `card_words.tsv`;
`cards.json` the specification). `build/`: the builder, its fonts, the browser capture, `INPUTS.tsv`, `EXPECTED.sha256`. `check_figure.py`: checks
every element. `RUN.txt`, `PACK.tsv`, `SHA256SUMS.txt`: the trial, the list of files, their sha256.

## Inputs

| input | sha256 |
|---|---|
| `data/cards.json` (this pack) | `52040b8fa2c82ea642785d6fc019bc21e01af8a094643e59732ceed65bb46ea4` |
| `data/pages.tsv` (this pack) | `55d421abeabe34c0c2cb972f2b9ae355a28510d24e319ec8e13bf21a32ea1492` |
| `data/lead_quotes.tsv` (this pack) | `dbad717a8575495415bcd8b845a2a92dc40d68b384629d3c5e4a2a8d4ae1e534` |
| `data/quotes.tsv` (this pack) | `a7d6e7b0d213ce910c77bd8feace198e2db51b7682b749b9506aefb41d89049c` |
| `data/dates.tsv` (this pack) | `a0b87ad7f8cf20c18c96fd94196eb6b6c46b785b538b6b5d921125e3a8341c5b` |
| `data/people.tsv` (this pack) | `4f00734e932574c111886afc89c583526263a14a0e5edd0ae573adf484adf22f` |
| `data/platforms.tsv` (this pack) | `35c4edb2eaa7c227271054a15785fb24de490e89596d57dfc89dbf7b502d4b92` |
| `data/card_words.tsv` (this pack) | `f5914e5cdaa46ea9b0dc31201109c85d11ea7ac27ae43d0b7753f98fb47f802d` |
| `build/build_cards.py` (this pack) | `66d09393ef4da648401ddf1a7dbd3d9169802c650827b814c95809562b1bc80f` |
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
| `$OUT/cards/card-1.html` | `3b6c2f8b2132c12c0f5ddcdba13bcf572ec9babb286e8758786331f5567ef298` |
| `$OUT/cards/elements.tsv` | `60538346a351b0a507b462347551175eaaa10988fbce6437738ae1c1eedf900f` |
| `$OUT/cards/claims.tsv` | `acfcfbc03ebe226d0757893947b9582a0dd29fbff2c96826dc169dc4f0953c22` |
| `$OUT/cards/card-1.png` | `27f5656e8598f85e0d89cfe73f16f85968f562bda18d4cdffeb3a71e7299169c` |

With another browser or font build the pixels may differ while the HTML, and so every string, stays the same: compare the HTML first.

## How to check every element

```sh
python3 -I -B "$ANALYSIS/posted/usaid_and_platforms_roster_card/check_figure.py"
python3 -I -B "$ANALYSIS/posted/usaid_and_platforms_roster_card/check_figure.py" --control
```

The first ends `CHECK PASS 74 elements`. The second plants 60 faults in memory, one at a time, each of which its own rule must report; it ends `CONTROL PASS: 60 of 60 changes reported`.

## What the trial showed

`RUN.txt`: the two blocks above run as written on a copy of this pack alone, placed at `posted/usaid_and_platforms_roster_card/` in an otherwise empty folder, without a network.
The fetch of the files from the Senate site ("The pages") was not part of the trial.
