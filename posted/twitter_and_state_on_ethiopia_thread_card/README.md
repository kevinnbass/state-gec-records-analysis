# Twitter to the State Department, Nov. 15, 2021: "getting any additional insights on dangerous narratives that are taking hold in/focused on Ethiopia that risk fueling ethnic violence"

![Twitter to the State Department, Nov. 15, 2021: "getting any additional insights on dangerous narratives that are taking hold in/focused on Ethiopia that risk fueling ethnic violence"](twitter_and_state_on_ethiopia_thread_card.png)

The tables behind it: [every claim with its file and page](claims.tsv), [the quotations and pages](data/), [every line drawn](elements.tsv). [What it does not show](#limits). [Sources](#sources). [Check it](#check-it).

## Limits

- No message of the thread asks Twitter to act on any content or account.
- The State Department thanks Twitter for its outreach. Who first sought whom is not settled by the pages.
- USAID stands nowhere on the thread's eight pages.
- The headline is part of a sentence. The whole sentence is in [data/messages.tsv](data/messages.tsv).
- The card ends on December 22, 2021. [Another card](../twitter_and_state_on_ethiopia_what_came_after_card/) shows what came after.
- The full list, with the file and page of each point, is in [LIMITS.md](LIMITS.md).

## Sources

State Department records on its Global Engagement Center, on the Senate page of Rand Paul. The pages used are marked "Released by Chairman Rand Paul". The sha256 of each file is in [SOURCE_FILES.tsv](../../SOURCE_FILES.tsv).

| File | Address on the Senate site |
| --- | --- |
| State2_Part_15 | [State2_Part_15_pp_06250-06695.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/State2_Part_15_pp_06250-06695.pdf) |
| State3_Part_03 | [State3_Part_03_pp_00883-01323.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_03_pp_00883-01323.pdf) |
| State3_Part_11 | [State3_Part_11_pp_04411-04851.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/State3_Part_11_pp_04411-04851.pdf) |

## Check it

```sh
git clone https://github.com/kevinnbass/state-gec-records-analysis.git
python3 -I -B state-gec-records-analysis/posted/twitter_and_state_on_ethiopia_thread_card/check_card.py
```

It ends with `ALL CHECKS PASS`. To draw the picture again, follow [REPRODUCE.md](REPRODUCE.md).
