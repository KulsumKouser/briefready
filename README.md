# BriefReady

Paste a vague client request. BriefReady returns a brief that separates **what the client confirmed**,
**what is unclear** and **what is missing**, quotes the client's exact words as evidence, builds a
deliverables checklist, ranks the questions to ask back, and updates itself when the client replies.

Team CodiFy (solo participant: Kulsum Kouser), CodeAstra India 2026, Round 3.

- Live product: https://briefready-vw2j.onrender.com
  (free hosting: the first visit after a quiet period can take up to a minute to wake up)
- Source code: https://github.com/KulsumKouser/briefready

## How to use it
1. Paste a client request, or click one of the three examples.
2. Click **Create brief**. The left side shows the request with the evidence highlighted
   (green = confirmed, amber = unclear). The right side lists every point.
3. Click a highlight to see its point, or click a point to see its words in the request.
4. Open **Questions** to see the questions to ask first, ranked by how much they block the work.
5. When the client answers, open **Client reply**, paste the answer, and click **Update brief**.
6. Edit the brief, checklist, questions or client message, then copy or download them.

## Features
Core (Round 2)
- Confirmed / Unclear / Missing labels, each with an exact quote from the client
- Server-side quote verification: a "Confirmed" point without a verified quote becomes "Unclear"
- Vague-term detection (about 45 terms) with the reason each term is ambiguous
- Clause-level hedge detection ("a website, and ordering if possible" confirms only the website)
- Readiness meter: how many of 9 key details are confirmed, and which are still open
- Editable draft brief, deliverables checklist and client message; copy buttons, copy everything, text download

The three Round 3 improvements
1. **Client reply update.** Paste the client's answer; the tool settles open points, quotes the reply as
   evidence, turns "optional" features into required or not required, flags conflicting answers (for example a
   changed budget) instead of overwriting, picks up newly mentioned features, and updates the meter and brief.
2. **Click-to-highlight evidence.** The request is shown with every quote marked in place; clicking links a
   point and its exact words in both directions, and cycles through points that share the same words.
3. **Question ranking by impact.** Each question gets an impact score (0-100) from how much it blocks the work
   (project size 95, deadline 90, budget 85, required-or-optional 80, platform 70, content 65, users 55,
   success goal 50, style words 45, approver 40), plus a "blocks" label and a reason. Questions on the same topic
   are merged, conflicts rank first, and the top three are shown as "Ask these first".

Reliability and fixes since Round 2
- Malformed JSON, wrong types, empty, too long and odd input all return clear messages, never an error page
- Results survive a page refresh (kept only in the browser tab's session storage, never on the server)
- A "server is waking up" message and a friendly error if the free host is slow or down
- "some investors" is no longer flagged as vague; quantity words count only before countable things
- Double clicks are safe: the button is disabled while working, and the same reply applied twice changes nothing

## Architecture
- `app.py`: Flask app. `POST /analyze` (analysis), `POST /reply` (client reply update), `GET /` and `GET /health`.
- Rule engine: pattern sets for vague terms, hedges, deliverables, features, dates, budgets and eight standard
  details, applied sentence by sentence and clause by clause.
- `locate()` finds each quote's position in the request for the highlight view.
- `rank_questions()` merges and scores questions; `readiness()` computes the meter.
- Optional AI mode: if `ANTHROPIC_API_KEY` is set, an LLM proposes items and questions from a prompt that treats
  the request as data. Every quote is then verified by the server, and the rule engine is the fallback.
  **The deployed link runs without a key, so it uses the rule engine.**
- `templates/index.html`: one page, vanilla JavaScript. The server is stateless: the browser sends the items back
  with each reply, and the server re-verifies every quote before using them.
- No database. Pasted requests are processed in memory and not stored. A per-connection rate limit protects the link.

## Run it
```
pip install -r requirements.txt
py app.py            # then open http://127.0.0.1:5000
py -m unittest -v    # 33 automated tests
```
Optional AI mode: set `ANTHROPIC_API_KEY` (and `LLM_MODEL`) before starting. Never commit a key.

Deploy (Render, free): build `pip install -r requirements.txt`; start
`gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 90`; set `PYTHON_VERSION` to `3.12.3`.
Every push to `main` redeploys automatically.

## Testing
See [TESTING.md](TESTING.md): 33 automated tests, 11 end-to-end browser checks, and a manual checklist.

## Known limitations
- The rule engine is keyword-based and English only; unusual wording can be missed or flagged wrongly.
- The reply update uses rules too, so it settles points the client states plainly ("The deadline is 20 December")
  but not answers hidden in long or indirect sentences.
- Highlights are shown for quotes from the original request; quotes from a reply are shown under their point.
- Applying a reply rebuilds the brief text, so manual edits to it are not kept.
- Free hosting sleeps when idle.

## Roadmap
Next (days): configure the optional AI mode on the live site; highlight reply quotes in a reply history view;
keep manual edits across reply updates; Hindi and Kannada requests.
Later (weeks): save projects with accounts; export to PDF and Word; templates for website, app and design projects;
read requests from email and chat tools; estimate effort and price from the confirmed scope.
Long term: a shared brief the client can answer inside the tool, so the loop of questions and replies happens in one place.

## Use of AI tools and contributions
Kulsum Kouser designed the product and is responsible for it: the idea, requirements, testing, deployment and
this documentation. AI assistance (Claude) was used to help write and review the code and tests. Every part was
run and tested before submission. Team members: 1 (solo).
