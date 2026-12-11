# Test questions and results

We wrote these questions from the guide, then ran every one through the whole pipeline with the real model (`gpt-4o-mini`) on 11 December 2026. The table shows what we expected and what happened. The full answers, cited sections and timings are in `eval/batch_results*.md`.

How to read it: **Type** says whether the guide can answer the question. The pass rule: for an answerable question the answer must cite one of the expected sections; for a not-covered question the app must say so and not guess. The automatic check is only a hint, so we also read the answers.

To repeat a run: `python eval/run_batch.py --cases eval/alex_cases.csv --out eval/batch_results_alex.md` (needs the API key; `--mock` runs offline).

**Summary: 43 of 46 passed.** The 3 misses are listed below with the reason.


## Starter set (demo questions and first checks)

| ID | Question | Type | Expected section | Result | Note |
|---|---|---|---|---|---|
| luggage-1pm | I've checked my suitcase at the terminal. Will it be in my cabin at 1pm? | Answerable | 7 or 11 | Pass | Demo question 1 (interpretation) |
| food-boarding | I'm hungry! Where can I get something to eat and when do those places open? | Answerable | 12 | Pass | Demo question 2 (facts) |
| pool-grill-close | What time does the Pool Grill close on boarding day? | Not covered | none (say so) | Pass | Demo question 3 (trap): the answer is not covered but the Pool Grill section must still be retrieved |
| hair-dryer | Can I bring a hair dryer in my carry-on? | Answerable | 9 | Pass |  |
| beer | Can I bring beer on board? | Answerable | 10 | Pass |  |
| carry-on-size | How big can my carry-on bag be? | Answerable | 5 | Pass |  |
| keycard-refund | How do I get a refund for a lost keycard? | Answerable | 15 | Miss | KNOWN MISS: the question says keycard and the guide says LoveByte Card |
| smoking | Can I smoke on the balcony? | Not covered | none (say so) | Pass | Not covered anywhere in the guide |

## Alex's passenger questions (18, three scenarios)

| ID | Question | Type | Expected section | Result | Note |
|---|---|---|---|---|---|
| Q01 | What can I keep in my carry-on? | Answerable | 5 | Pass | Carry-on |
| Q02 | What should I keep in my carry-on for check-in? | Answerable | 5 or 2 | Pass | Carry-on |
| Q03 | I'm about to hand over my suitcase. What should I keep with me? | Answerable | 5 or 6 | Pass | Carry-on |
| Q04 | What can I keep on me? | Answerable | 5 or 9 | Pass | Carry-on |
| Q05 | Can I keep anything with me? | Answerable | 5 or 9 | Pass | Carry-on |
| Q06 | So when can I expect my bags? | Answerable | 7 or 11 | Pass | Luggage |
| Q07 | How long before I get my luggage in my room? | Answerable | 7 or 11 | Pass | Luggage |
| Q08 | When can I expect my suitcase to arrive in my room? | Answerable | 7 or 11 | Pass | Luggage |
| Q09 | What time will my suitcase arrive at my specific cabin? | Answerable | 7 or 11 | Pass | Luggage |
| Q10 | How will I get my luggage? | Answerable | 7 or 20 | Pass | Luggage |
| Q11 | Will my luggage be delivered for me, or do I have to pick it up somewhere? | Answerable | 7 | Pass | Luggage |
| Q12 | Where can I find my bags after departure? | Answerable | 20 or 7 | Pass | Luggage; ambiguous: after the cruise (section 20) or after boarding (section 7) |
| Q13 | I've just boarded the ship. How can I order food and drinks? | Answerable | 12 or 13 | Pass | Food and drinks |
| Q14 | Where can I get something to eat right now? | Answerable | 12 | Pass | Food and drinks |
| Q15 | How do I pay for food and drinks on board? | Answerable | 15 or 12 or 13 | Pass | Food and drinks |
| Q16 | How long before we're served dinner? | Answerable | 12 or 11 or 13 | Pass | Food and drinks |
| Q17 | I'm hungry. When can I get food? | Answerable | 12 | Pass | Food and drinks |
| Q18 | I'm thirsty. Where can we find drinks? | Answerable | 12 or 10 | Pass | Food and drinks |

## Extra coverage questions (Sella)

| ID | Question | Type | Expected section | Result | Note |
|---|---|---|---|---|---|
| x-documents | What documents do I need to bring to the terminal? | Answerable | 2 | Pass |  |
| x-checkin | Do I have to check in online before I arrive? | Answerable | 3 | Pass |  |
| x-arrive | What time should I arrive at the terminal? | Answerable | 3 or 4 or 11 | Pass | The arrival window is explained in the online check-in section |
| x-liquids | Can I bring a bottle of wine in my bag? | Answerable | 10 | Pass | Section on drinks |
| x-tags | How do I label my suitcase? | Answerable | 6 | Pass |  |
| x-cabin-ready | When can I get into my cabin? | Answerable | 8 or 11 | Pass |  |
| x-allergy | I have a nut allergy. Who do I tell? | Answerable | 14 | Pass |  |
| x-drill | Do I have to go to the safety drill? | Answerable | 17 | Pass |  |
| x-wifi | How much does Wi-Fi cost? | Answerable | 16 | Pass |  |
| x-medication | Can I bring my medication on board? | Answerable | 18 | Pass |  |
| x-wheelchair | I use a wheelchair. Can I get on the ship? | Answerable | 18 | Pass |  |
| x-ports | Do I need my passport when I go ashore? | Answerable | 19 or 2 | Pass |  |
| x-leaving | When do I have to leave the cabin on the last morning? | Answerable | 20 | Pass |  |
| x-help | Who do I call if I lose my bags? | Answerable | 21 or 7 | Miss | KNOWN MISS: the guide says go to Guest Services if bags have not arrived; the model said not covered |
| x-card | What is the LoveByte Card for? | Answerable | 15 | Pass |  |
| x-service | Is the service charge optional? | Answerable | 16 | Pass |  |
| x-trap-spa | What time does the spa open on boarding day? | Not covered | none (say so) | Pass | Trap: guide does not give spa hours |
| x-trap-kids | Is there a kids' club for toddlers? | Not covered | none (say so) | Pass | Trap: not covered |
| x-trap-pets | Can I bring my dog? | Not covered | none (say so) | Pass | Trap: not covered |
| x-trap-refund | Can I get my money back if I miss the ship? | Not covered | none (say so) | Miss | Trap: refunds are not covered. The model answered No from the missed-ship rule (own expense to the next port): an inference the guide does not state |

## The misses

- **keycard-refund:** the question says "keycard", the guide says "LoveByte Card", so keyword retrieval never finds the section (it ranks 17th). This is our main limitation. Next step: embeddings.
- **x-help ("Who do I call if I lose my bags?"):** the guide says to go to Guest Services if bags have not arrived. The model said "not covered" although the guide covers it in other words ("have not arrived"). The exact reason is not known; the wording of the question matters.
- **x-trap-refund ("Can I get my money back if I miss the ship?"):** the guide says a guest who misses the ship pays their own way to the next port, and says nothing about refunds. The model answered "No", an inference the guide does not state. A mild case of going beyond the source.

## Other things we saw while testing

- The model sometimes rewrote a quote or joined two sentences, and the validator rejected the answer. We made the quote rule in the prompt stricter and added one retry. After that, no answer failed validation across these questions.
- The validator also had to learn to ignore bold marks, bullet marks, and an ellipsis between two real parts of a quote. The words themselves must still match exactly.
- A question the guide cannot answer still retrieves unrelated sections, so "not covered" depends on the prompt and the model, not on retrieval. It held for spa hours, the kids' club, pets, smoking and the Pool Grill closing time.
