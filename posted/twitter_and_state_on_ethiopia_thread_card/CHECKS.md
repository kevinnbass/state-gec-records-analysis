# What check_card.py checks

- c1: every quotation on the card is one whole sentence (in the last row, one whole line of a list) of ONE message of `data/messages.tsv`, word for word (apostrophes and spaces folded).
- c2: every day drawn is the day that message's own header prints, parsed from the header as printed.
- c3: John Hughes is named for Twitter's rows; a State Department writer is "A State Department writer (name blacked out)", with an office only
  where that message's own signature prints one, and then only that office.
- c4: the page under each day is the message's own page(s).
- c5: every quoted string of the invitation stands on p. 170 as read; its day is the day its header prints; no meeting day or hour is drawn.
- c6: the headline is "Twitter to the State Department", the day of message 3, and a contiguous run of one sentence of message 3.
- c7: the strings as drawn (`elements.tsv`, written by the builder) are the card's strings, and each row's strings name their message.
- c8: no hour is drawn.
- c9: the rows stand in the thread's order of time.
- c10: the title drawn for John Hughes in the first row stands on p. 193 as read and in the file's own text of that page (`data/pages.tsv`), the
  row's who-line names p. 193 as what it rests on, and the first foot line names the page.

`--control` plants, each in a copy held in memory: a word dropped from a quotation; two messages joined in one quotation; message 23 given an
office; a day that is not the header's; the invitation's label changed; a meeting day drawn for the invitation; the headline cut inside its
run; a wrong page; a drawn string unlike the card's string; an hour drawn; two rows out of order; the headline stopped before which narratives; a
title not as p. 193 prints it; the who-line of the first row no longer resting on p. 193; p. 193 gone from the foot. Each is reported.
