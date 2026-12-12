# What check_card.py checks

- c1: every quotation of a row is one whole sentence of ONE message of `data/messages.tsv`, word for word (apostrophes and spaces folded).
- c2: every day drawn is the day that message's own header prints, parsed from the header as printed.
- c3: Twitter's rows read "Neema Guliani, Twitter, to a State Department address", with no title, only for messages from Neema Guliani
  whose To line prints a state.gov address; the Global Engagement Center's
  rows name "A State Department writer (name blacked out)" with the office exactly as that message's own signature prints it, and no other;
  every addressee named stands in the message's To line (or, where no To line is printed, in its greeting).
- c4: the page under each day is the message's own page(s).
- c6: the headline is "Twitter to the State Department", the day of message M1, and item 1 of M1's list, whole as printed but for its list number "1. ".
- c7: the strings as drawn (`elements.tsv`, written by the builder) are the card's strings, and each row's strings name their message.
- c8: no hour is drawn.
- c9: the rows stand in order of time.
- c11: every drawn string lies inside the card's margins, and no two drawn strings overlap.
- c12: no month and day, and no person's name, is broken across two drawn lines.
- c13: two rows of one day stand in the order of the times their own headers print (both +0000, or both of one local form).

`--control` plants, each in a copy held in memory: a word dropped from a quotation; two messages joined in one quotation; a Twitter name given
a title; a State Department writer given an office the row's signature does not print; a day that is not the header's; the headline cut
inside its line; a wrong page; a drawn string unlike the card's string; an hour drawn; two rows out of order; a string past the margin; two
strings overlapping; an addressee not in the message's To line; a date broken across two lines; a later row's own header earlier than the row above it. Each is reported.
