# 17 documents in the State Department's records on its Global Engagement Center name Germany's AfD. One lists a Center report on Twitter accounts that "Promote AfD, the Left, and Closer Relations with Russia".

![17 documents in the State Department's records on its Global Engagement Center name Germany's AfD. One lists a Center report on Twitter accounts that "Promote AfD, the Left, and Closer Relations with Russia".](afd_card_1_the_count.png)

The tables behind it: [every claim with its file and page](claims.tsv), [the quotations and pages](data/), [every line drawn](elements.tsv). [What it does not show](#limits). [Sources](#sources). [Check it](#check-it).

## Limits

- No page shows anything about the party sent to a platform or asked of one.
- No page shows that the Center acted against the party, monitored the party's own accounts, or sought its ban.
- The report on Twitter accounts stands in the records by its title only. The report itself is not in them.
- The case that lists the party under "Perpetrator Information" comes from Germany's Federal Foreign Office. It is not a judgment of the Center.
- 17 counts the documents that name the party in their own text, copies counted once. Three more that only hold its letters are left out.
- The full list, with the file and page of each point, is in [LIMITS.md](LIMITS.md).

## Sources

State Department records on its Global Engagement Center, on the Senate page of Rand Paul. The pages used are marked "Released by Chairman Rand Paul". The sha256 of each file is in [SOURCE_FILES.tsv](../../SOURCE_FILES.tsv).

| File | Address on the Senate site |
| --- | --- |
| State1_Part_05 | [State1_Part_05_pp_01841-02300.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/State1_Part_05_pp_01841-02300.pdf) |
| State1_Part_06 | [State1_Part_06_pp_02301-02760.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/State1_Part_06_pp_02301-02760.pdf) |
| State1_Part_13 | [State1_Part_13_pp_05521-05980.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/State1_Part_13_pp_05521-05980.pdf) |
| State1_Part_14 | [State1_Part_14_pp_05981-06440.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/State1_Part_14_pp_05981-06440.pdf) |
| State1_Part_16 | [State1_Part_16_pp_06900-07358.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/State1_Part_16_pp_06900-07358.pdf) |
| State1_Part_17 | [State1_Part_17_pp_07359-07817.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/State1_Part_17_pp_07359-07817.pdf) |
| State1_Part_19 | [State1_Part_19_pp_08277-08735.pdf](https://www.paul.senate.gov/wp-content/uploads/2026/12/State1_Part_19_pp_08277-08735.pdf) |

## Check it

```sh
git clone https://github.com/kevinnbass/state-gec-records-analysis.git
python3 -I -B state-gec-records-analysis/posted/afd_in_the_state_department_records_card_set/check_card.py
```

It ends with `0 failures`. To draw the pictures again, follow [REPRODUCE.md](REPRODUCE.md).

## The other cards

### Card 2: The Center's own words.

![The Center's own words.](afd_card_2_the_centers_own_words.png)

### Card 3: A contractor's draft, and Germany's own case.

![A contractor's draft, and Germany's own case.](afd_card_3_a_contractors_draft_and_germanys_case.png)

### Card 4: Studies the Center passed on or co-sponsored.

![Studies the Center passed on or co-sponsored.](afd_card_4_studies_the_center_passed_on_or_cosponsored.png)

## All 17 documents, and the summary one page earlier

- [afd_all_17_documents_1.png](afd_all_17_documents_1.png)
- [afd_all_17_documents_2.png](afd_all_17_documents_2.png)
- [afd_all_17_documents_3.png](afd_all_17_documents_3.png)
- [afd_all_17_documents_4.png](afd_all_17_documents_4.png)
- [afd_all_17_documents_5.png](afd_all_17_documents_5.png)
- [afd_extra_the_summary_one_page_earlier.png](afd_extra_the_summary_one_page_earlier.png)
