# Lowest risk: The New York Times. Highest risk: the New York Post.

![Lowest risk: The New York Times. Highest risk: the New York Post. Of disinformation, says a news rater that won $100,000 in a State Department contest. A scale from green to red. At the green end its ten lowest risks: NPR, AP News, The New York Times, ProPublica, Insider, USA Today, The Washington Post, BuzzFeed News, Wall Street Journal, HuffPost. At the red end its ten highest risks: New York Post, Reason Magazine, RealClearPolitics, The Daily Wire, TheBlaze, OAN, The American Conservative, The Federalist, Newsmax, The American Spectator. Below, who judged the contest that this rater won: eleven figures, six in blue with State Department jobs or titles, five in gray from elsewhere. The foot: the contest was in 2021, the ratings are from December 2022, and the $100,000 was for work in East Asia and Europe, not for these ratings.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

The rater is the Global Disinformation Index, GDI for short, from Britain. In December 2022 it published [a report on 69 American news sites](https://reason.com/wp-content/uploads/2023/02/gdi_us-mmr-22.pdf). On page 5 it names the ten sites with the lowest and the ten with the highest "level of disinformation risk", in this order:

| Lowest risk | Highest risk |
| --- | --- |
| NPR | New York Post |
| AP News | Reason Magazine |
| The New York Times | RealClearPolitics |
| ProPublica | The Daily Wire |
| Insider | TheBlaze |
| USA Today | OAN |
| The Washington Post | The American Conservative |
| BuzzFeed News | The Federalist |
| Wall Street Journal | Newsmax |
| HuffPost | The American Spectator |

On page 4 it calls its ratings "independent, trusted and neutral" and says that advertisers use them. [The table](tables/the_ten_and_the_ten.tsv).

## Who judged the contest that it won

In 2021 GDI won $100,000 in the U.S.-Paris Tech Challenge, a contest that the State Department's Global Engagement Center sponsored. The packet for the judges, page 413 of [a file that Senator Rand Paul released on December 3, 2026](https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_01_pp_00001-00441.pdf), lists eleven of them. Six had jobs or titles at the State Department, its embassies or the center; one of the six was an independent consultant to the center. Five came from elsewhere. [All eleven, by office](tables/the_eleven_judges.tsv).

The contest, the letter to Senator Grassley and the papers behind it stand on [the page about the judges](../six_of_eleven_who_picked_a_news_rater_had_state_department_titles/README.md).

## What speaks against a big reading

1. **The $100,000 was for East Asia and Europe.** The State Department wrote that no domestic work was in the award. The American report came a year after the award had ended.
2. **The names of the judges were public** on the contest's web page since September 2021.
3. **An internal panel had cut 30 groups to eight** before the judges saw them.
4. **The report counts both parties as targets alike:** 38 percent of the articles with targeting language went at Democrats, another 38 percent at Republicans.
5. **The Wall Street Journal is among the ten lowest risks, too.**

## Check it

`python3 -B build/count.py --check` compares the tables, the page and every pixel of the card. `sha256sum -c MANIFEST.sha256` compares the files.
