# Source shortlist

Goal: one public source, 20 to 60 pages, text or markdown (avoid scanned or two-column PDFs), no private data. Check the license and note it in the README. I did not download anything. Search results confirmed that these pages exist; I have not read them in full or checked licenses.

| Option | Audience | Where | Notes |
|---|---|---|---|
| GitLab handbook: general onboarding | New employees | https://handbook.gitlab.com/handbook/people-group/general-onboarding/ (also https://handbook.gitlab.com/handbook/company/culture/all-remote/onboarding/) | Public, HTML pages. Save a few pages as markdown or text. Pick related pages to make one source. |
| WHO guidelines on hand hygiene in health care | New nursing staff or students | https://www.who.int/publications/i/item/9789241597906 | Official publication page. A chapter-by-chapter HTML version is on NCBI Bookshelf (https://www.ncbi.nlm.nih.gov/books/n/whohand/), which avoids PDF extraction problems. Use one part, not the whole book. |
| Open-source contributor guide | New developers | CNCF template: https://contribute.cncf.io/projects/best-practices/templates/contributing ; or any project's `CONTRIBUTING.md` on GitHub | Already markdown. Check that the file is long enough (a few thousand words) to make retrieval worthwhile. |
| University student handbook or code of conduct | New students | Choose one on a university site | Not searched yet. Prefer a text-based page or PDF. Check the license. |

## How to decide quickly
1. Measure: run `python app.py` on it and read the `characters` and `approx_tokens` numbers.
2. Under about 6,000 tokens: direct injection is fine. Above that, or if answers sit in different sections: retrieval.
3. Write three test questions it can answer and two it cannot. If you cannot, pick another source.

## Healthcare note
If you choose a clinical source, add "not medical advice" to the output, keep answers strictly to the text, and use the not-covered response generously.
