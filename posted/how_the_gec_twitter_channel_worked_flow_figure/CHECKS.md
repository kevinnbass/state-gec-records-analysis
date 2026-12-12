# What check_figure.py checks (both pictures)

- c1: every drawn quotation is word for word the reading of one message in `data/readings.tsv`, and that reading stands EQUAL beside the ruled quotation table (or its supplement).
- c2: every day drawn is the day that message's own header prints, parsed from the header as printed.
- c3: a State Department writer is drawn as "State Department writer (name blacked out)", with "GEC Technology Engagement Team" only where
  that message's own signature prints "Technology Engagement Team" and "Global Engagement Center"; a Twitter writer by the name the page prints;
  every quoted run in a who-line is read in that row's messages.
- c4: the page beside each day is that message's own page (with the page of its header where the header stands on the page before).
- c5: every drawn day falls from Jan. 20, 2021 to Oct. 27, 2022, the dates the sub-lines print.
- c6: the strings as drawn (`count_elements.tsv`, `threads_elements.tsv`, written by the builder) are the plans' strings, line for line.
- c7: no hour is drawn. c8: retired in this folder; a sentence of a message dated outside the two dates cannot be drawn without failing c1 and c5.
- c9: the count picture draws the count label once, in its one passed form, and "23" nowhere else; the threads picture draws no count; no
  "29", no per cent sign; the panel title is the passed one.
- c10: every drawn string lies inside the margins, and no two drawn strings, bars, marks or arrows overlap.
- c11: the five bars carry the passed labels and the recount of `data/counts_on_the_21.tsv` (each EQUAL beside the ruled table's numbers), sum to 21, start
  at one base, and their lengths are to one scale within one pixel.
- c12: the strip's marks are the 23 days of `data/strip_days.tsv`, each on its day within one pixel, in the writer's colour; two marks of one day
  stand side by side; the ticks are plain calendar ticks, and no word at the strip says first, last, start or end.
- c13: the threads picture's column heads are the passed ones; arrows join only neighbouring quoted cells of one thread, none touches a grey cell or a
  band, and the one arrow label is "6 days later", on thread 1.
- c14: at most one red run in a quotation, each inside its quotation.
- c15: no handle and no address is drawn.

`--control` plants, each in a copy held in memory: a word dropped from a quotation; a day that is not the header's; an office no signature
prints; who-line words not read; a wrong page; a day outside the dates; a drawn string unlike the plan; an hour drawn;
a count on the threads picture; the count label altered; a bar that is not the recount; a bar not to scale; a mark off its day; the two
marks of April 20, 2021 stacked; a mark missing; an end word at the strip; an arrow into a grey cell; an arrow label with other words; two red
runs in one quotation; a string past the margin; two strings overlapping; a handle drawn. Each is reported.
