# The one slide: text to paste

Paste the block between the lines into PowerPoint or Google Slides. Use a title, a subtitle and six bullets. Do not add more. Suggested layout: title and subtitle at the top, bullets below in one column, a large font (at least 24 pt) so it reads on a shared screen.

---

**Pip: a cruise concierge for first-time passengers**
Vessela and Alex

*Every answer quotes the official guide. When the guide is silent, Pip says so.*

- **Source:** Lantern Bay guest guide (fictional, written by us): 25,634 characters, 21 sections
- **Task and audience:** answer a first-time passenger's question in plain language
- **Output:** answer card with evidence quotes and a "not covered" note, saved as .md and .json
- **Context:** keyword retrieval of the top 5 sections, not the whole guide
- **Model:** gpt-4o-mini, 3 to 6 seconds and about 0.03 cents per question
- **Limitation:** keyword search misses words the guide never uses ("keycard" vs "Lantern Card"). Next: embeddings

---

## What to say (about 30 seconds)

"This is Pip, a cruise concierge for first-time passengers. Our source is a guest guide for a fictional cruise line, because we wanted a source we could check fact by fact. The guide is just over our limit for putting everything into the prompt, so we retrieve the five best sections for each question. The model is gpt-4o-mini, about three to six seconds per answer. Two things matter: every answer comes with quotes that our code checks word for word against the guide, and if the guide has no answer, Pip says so instead of guessing. Let me show you."

Then go straight to the live demo.

## If someone asks
- **Why fictional?** Real cruise-line pages do not clearly allow reuse, and a fictional guide lets us check every fact. The fact table is in `docs/fact_table.md`.
- **Why retrieval, not the whole guide?** The guide is 25,634 characters; our limit for direct injection is 24,000. Retrieval keeps the prompt to about a quarter of the guide, and it is the method the brief asked us to explain.
- **Why not just ChatGPT?** It did not invent an answer in our tests. What we add is no copy-paste, quotes verified by code, a saved evidence file and a simple passenger screen. Results are in `docs/demo_script.md`.
