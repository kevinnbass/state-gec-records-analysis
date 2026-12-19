# Limits of the card set

Each point names the file and page it rests on. "The set" is the State Department records on its Global Engagement Center (GEC) released on Senator Rand Paul's Senate page (data/pages.tsv gives each file's address and sha256).

## What no page shows

- **Platforms.** No page shows anything about the party sent to a platform or asked of one.
  Every one of the 20 documents in data/DOCUMENTS.tsv carries "no page shows it" in its column sent_to_or_asked_of_a_platform. On card 1, "(U) Media: Twitter" (State1_Part_19_pp_08277-08735.pdf, p. 236) names the medium the listed report is about; it records no step taken with the company.
- **No act against the party.** No page shows that the Center acted against the party, monitored the party's own accounts, or sought its ban. The study on card 4 (State1_Part_13_pp_05521-05980.pdf, p. 349) is about 1,084 far-right followers of the party's account, not about the party (data/DOCUMENTS.tsv, D06).

## Reports named but not in the set

- **GEC2021-EUR-595.** Only its number and title stand in the set, in footnote 17 of the joint report (State1_Part_14_pp_05981-06440.pdf, p. 205, printed page 12): "GEC Report: GEC2021-EUR-595 "AfD and Other Far-Right Accounts Tweet About COVID-19 and the Green Party Likely Amplified by Accounts Engaged in Inauthentic and Coordinated Behavior"". The report itself is not in the set.
- **The report behind cut 1's title.** The "Interagency Reporting Summary" (State1_Part_19_pp_08277-08735.pdf, pp. 235 and 236) lists it by its title only ("(U) GEC: Most Central Twitter Accounts Interacting with German MPs Promote AfD, the Left, and Closer Relations with Russia, While Spreading Xenophobic and Islamophobic Content."). The report itself is not in the set. The e-mail that carries the summary (p. 234, June 29, 2021) calls it "the final GEC-DHS unclassified report for the NSC"; no page shows that it was sent.

## Whose words

- **The outside report is not the Center's.** "Russian Influence Campaigns in German" (title as printed; State1_Part_05_pp_01841-02300.pdf, pp. 71 and 90) names no author and no date on its pages. The e-mail that carries it (p. 70) was forwarded inside the State Department in April 2017, the first time by a GEC sender, as having come from the International Centre for Counter-Terrorism in The Hague (data/DOCUMENTS.tsv, D01).
- **The perpetrator line is Germany's.** "Perpetrator Information / Individual social media users, magazine Emma, political party AfD, RT Germany" stands in a case headed "CASE CONTRIBUTION BY: Germany | Federal Foreign Office" (State1_Part_16_pp_06900-07358.pdf, p. 189, printed page 43), in a joint report of the Center with partner governments ("Report Contributors: European External Action Service, Canada, Germany, Slovakia, United Kingdom, United States"; data/DOCUMENTS.tsv, D03). It is the contribution of Germany's Federal Foreign Office, not a judgment of the Center.
- **The contractor's draft** (State1_Part_06_pp_02301-02760.pdf, p. 65) has no author or date on its pages; the e-mail that carries it (p. 51, March 6, 2019) is signed by an independent contractor of the Center (data/DOCUMENTS.tsv, D05).

## The study the Center co-sponsored, in its own qualifying words

Card 4 shows both of its findings on State1_Part_13_pp_05521-05980.pdf, p. 349. Between them the page prints, whole:

> While numerous qualifications, detailed in our discussion and conclusion, attach to this finding, our results nonetheless underline the importance of avoiding over-conflating the online activity, engagement, and ecosystems of political parties’ far-right followers with more fringe violent right-wing extremist individuals, groups, and movements, with con- comitant implications for policy and practice.

The page before (State1_Part_13_pp_05521-05980.pdf, p. 348) prints, whole:

> To be clear, this report does not broadly imply that AfD, RN, or their networks of supporters are themselves violent extremists, but instead iden- tifies AfD and RN as subsets of the broader far-right, which includes far-right individuals, parties, groups, and movements, and their more extremist elements.10

Both are given as read on the 300 dpi page images in pages/: "con-" / "comitant" and "iden-" / "tifies" are broken at a line end on the page, and "10" is a raised footnote mark. The same report stands a second time in the set (State1_Part_15_pp_06441-06899.pdf, pp. 125 to 172), not used here.

## The three documents not counted

The count on card 1 is 17: the documents that name the party in their own text (data/DOCUMENTS.tsv, column names_the_party_in_its_own_text = yes). Three more hold the party's letters but are not counted, each with the reason the record gives:
- D17, e-mail thread, subject "Re: Let's save this entry for when we have something more solid." (State1, Part 08 pp. 122-124): names only the youth organisation Junge Alternative für Deutschland.
- D19, "Katehon Authors, in English, 6/2/17" (State1, Part 07 pp. 382-460; Part 08 pp. 1-4): the words stand only in the title of a listed article; the page does not say the title means the party.
- D20, "Lessons from the Information War: ..." (J.D. Maddox; State1, Part 11 pp. 315-328; Part 14 pp. 166-179): the letters stand only inside the web address of a cited article.
They stand apart on the fifth list picture, under their own head. Two further rows of the record (N1, N2) are "not the party" and are not drawn.

## What was not searched

The count is of the State Department set (23,908 pages: its text layer and the transcriptions of its picture pages). Other sets released on the same Senate page were searched for the party too: the Homeland Security records released on Dec. 18, 2026 hold one sentence that names it, three times over, in copies of the Center's report 'Pillars of Russia's Disinformation and Propaganda Ecosystem'; about 6,750 pages of that set are pictures without a text layer and were not searched.

## The cuts

Cut from the page images; lines re-broken to fit, no word changed. Each printed line of a cut is drawn as one or more pieces, cut at a gap between words, and the pieces are stacked so that the type stands at least 70 px a line on a 3000 px card. A line of the page may therefore stand as two lines on a card. layout.tsv gives every piece: its cut, its box inside the cut and its scale. The wash under the marked words is a darken blend: no letter's pixels change (check_card.py c7).
Where a cut shows part of a page, the label says what is left out. No cut opens or ends on half a sentence that it does not mark: on card 2 the cut of p. 205 begins at "Coordinated activity" (the sentence before it is not shown), and on card 4 the cut of p. 71 shows the theme alone, its label quoting the lead-in's words "four key themes" and "Russian online disinformation networks".
