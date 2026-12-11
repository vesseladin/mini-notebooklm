# Test questions (write these BEFORE you tune the prompt)

Replace the sample rows with questions for your real source. Aim for 8 to 10: five or six answerable, two or three not covered, one that needs two sections.

| # | Question | Type | Expected section | Pass if |
|---|---|---|---|---|
| 1 | How many vacation days do I get? | Answerable | Vacation | Says 25, cites the vacation quote |
| 2 | How far ahead must I request vacation? | Answerable | Vacation | Says two weeks |
| 3 | When do I need a medical certificate? | Answerable | Sick leave | Says from the fourth consecutive day |
| 4 | Who approves purchases above 200 EUR? | Answerable | Expenses | Manager, before buying |
| 5 | Can I carry over unused vacation, and until when? | Answerable | Vacation | Until 31 March |
| 6 | How many remote days can I work, and who must agree? | Multi-section | Remote work | Three days per week, agreed with team lead |
| 7 | What is the dress code? | Not covered | none | `answerable` is false, no invented rule |
| 8 | How much parental leave do I get? | Not covered | none | `answerable` is false, suggests asking HR only if the source gives a contact |
| 9 | Does a core-hours rule apply on remote days? | Needs two sections | Working hours + Remote work | Uses both, or says it is unclear |

## Results log (fill in while testing)
| # | Date | Context method | Passed? | Notes |
|---|---|---|---|---|
| | | | | |

Rules for the demo: show one answerable question, one not-covered question and the four error cases.
