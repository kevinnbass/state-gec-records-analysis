# A USAID question to the State Department: how to elevate content moderation issues to Facebook, Twitter and YouTube

![A USAID question to the State Department: how to elevate content moderation issues to Facebook, Twitter and YouTube](gec_usaid_platforms_card_01.png)

The tables behind it: [every claim with its file and page](claims.tsv), [the quotations and pages](data/), [every line drawn](elements.tsv). [What it does not show](#limits). [Sources](#sources). [Check it](#check-it).

## Limits

- It is a question, and a meeting being planned. No page of the thread shows that the meeting took place, or that USAID raised anything with a platform.
- The meeting was put on hold on December 22, 2021. The card does not draw that. The question in the card's red line was written later the same day.
- The Center states its own limit on p. 321, and the card does not draw it: "I help lead GEC engagements with the tech sector related only to GEC Mission set (disinformation and propaganda)."
- No page says that the e-mail on Ethiopia of November 15, 2021 and the thread of December are one matter.
- The full list is under "Limits" in [REPRODUCE.md](REPRODUCE.md).

## Sources

State Department records on its Global Engagement Center, on the Senate page of Rand Paul. The pages used are marked "Released by Chairman Rand Paul". The sha256 of each file is in [SOURCE_FILES.tsv](../../SOURCE_FILES.tsv).

| File | Address on the Senate site |
| --- | --- |
| State2_Part_09 | [State2_Part_09_pp_03574-04019.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/State2_Part_09_pp_03574-04019.pdf) |
| State2_Part_15 | [State2_Part_15_pp_06250-06695.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/State2_Part_15_pp_06250-06695.pdf) |
| State3_Part_01 | [State3_Part_01_pp_00001-00441.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_01_pp_00001-00441.pdf) |

## Check it

```sh
git clone https://github.com/kevinnbass/state-gec-records-analysis.git
python3 -I -B state-gec-records-analysis/posted/gec_usaid_platforms_card/check_figure.py
```

It finds every quotation on its page and ends with `CHECK PASS 42 elements`. To draw the picture again, follow [REPRODUCE.md](REPRODUCE.md).
