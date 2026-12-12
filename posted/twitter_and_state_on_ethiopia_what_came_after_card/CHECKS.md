# What check_card.py checks

- c1: every quotation on the card (rows, headline, the set-apart block) is one whole sentence, or in row 3 one whole line, of ONE row of `data/messages.tsv`, word for word (apostrophes and spaces folded).
- c2: every day drawn is the day that message's own header prints, parsed from the header as printed; the headline's day and its "The State Department to Twitter" are its message's.
- c3: Twitter's rows are John Hughes's messages, with a title only where that message's own signature prints it; a State Department writer is "A State Department writer (name blacked out)", only where the message's own header prints a state.gov address, with an office only where that message's own signature prints one; row 1 never says "Foreign Affairs Officer".
- c4: the page under each day is the message's own page(s).
- c5: row 3's small line gives the signature and the counts under "Who" as that acceptance prints them.
- c6: the set-apart block is joined to no row.
- c7: the strings as drawn (`elements.tsv`, written by the builder) are the card's strings.
- c8: no hour from a header is drawn (row 3's quoted "When" line is the page's own line).
- c9: the rows stand in order of time.
- c10: CARD is explained once in the sub-line, in the e-mail's own words.
- c11: the card's own words (outside quotation marks) hold none of the words it must not say: that anyone asked Twitter to act, that a meeting took place, that USAID sent, flagged or funded anything, a spelled-out form of T&S, a count over the release, "USAID Files", "as the State Department released", a pronoun for a person, "censor".
- c12: the foot names every page in `pages/` and says which are pictures read by eye.

`--control` plants each of these faults in a copy held in memory, and each is reported: a word dropped from a quotation; two messages joined in one
quotation; "Foreign Affairs Officer" on row 1; a day not the header's; a wrong page; an hour drawn; rows out of order; the acknowledgement changed; a
forbidden word in a who-line; a title not as signed; a count not as printed; CARD not in the e-mail's words; T&S spelled out; "the meeting took place";
"USAID funded"; a pronoun; a headline day not its message's; a drawn string unlike the card's; the set-apart block joined to a row; a page missing from
the foot; "as the State Department released".
