# Example answer

One real saved answer, copied from output/ (that folder is not in the repository). Question 1 of the demo, run with the real model on 11 December 2026. The app saves a file like this for every answer, as Markdown and JSON.

---

# Source-grounded answer

- **Source:** lovebyte_guest_guide.md
- **Question:** I've checked my suitcase at the terminal. Will it be in my cabin at 1pm?
- **Context method:** retrieval (Source is 25,783 characters; kept the top 5 sections by keyword score (5 had any match).)

## Answer
No, your suitcase will not be in your cabin at 1 p.m. It will be delivered between 3:00 p.m. and 6:30 p.m.

## Evidence
- **S08**: "Crew then deliver the bags to cabin doors in deck order."
- **S08**: "Most guests receive their bags between 3:00 p.m. and 6:30 p.m."

## Context sent to the LLM
- S21: 20. Leaving the ship at the end (score 4.32)
- S12: 11. Boarding day timeline (score 3.892)
- S05: 4. Arriving at the terminal (score 3.884)
- S08: 7. When your luggage reaches the cabin (score 3.495)
- S07: 6. Checked luggage and luggage tags (score 3.32)
