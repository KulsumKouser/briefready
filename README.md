# BriefReady (Team CodiFy, CodeAstra India 2026, Round 2)

Paste a vague client request. BriefReady returns a draft brief that separates
**Confirmed requirements**, **Unclear wording** and **Missing decisions**, quotes the client's
original words, builds a deliverables checklist, and lists the questions to ask the client.
Everything is editable and can be copied.

Participant: Kulsum Kouser (solo team).

## Run locally
```bash
pip install -r requirements.txt
# optional: enables AI analysis. Without it the built-in rule checks are used.
export ANTHROPIC_API_KEY=your_key      # Windows PowerShell: $env:ANTHROPIC_API_KEY="your_key"
python app.py                          # open http://127.0.0.1:5000
```

## Deploy (Render, free)
1. Push this folder to a public GitHub repository (never commit your key).
2. Render > New > Web Service > connect the repo. Build: `pip install -r requirements.txt`.
   Start: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 90`.
3. Add environment variable `ANTHROPIC_API_KEY` (optional) and `LLM_MODEL` if you want another model.
4. Open the public URL in an incognito window and test the example request.

## How it works
1. `POST /analyze` receives the pasted request (max 4000 characters).
2. If an API key is set, an LLM returns structured JSON: items labelled confirmed / unclear / missing,
   each with an exact quote, plus prioritised questions.
3. **Quote validation:** the server checks that every quote exists in the original text.
   A "confirmed" item without a verified quote is moved to "unclear". This is how the tool avoids
   presenting an invented detail as a fact.
4. **Rule-based layer:** a vague-word list (modern, simple, ASAP...) and checks for deadline, budget,
   project size, audience, content, platform, success goal and approval. It also acts as the fallback
   if the AI call fails or no key is set, so the product always returns a result.
5. The browser builds the editable brief (only confirmed items go into "Confirmed requirements",
   everything else reads "To be confirmed"), the checklist and the question list.

## Completed features
- Paste a request and create a brief in one step
- Confirmed / Unclear / Missing labels with exact quotes from the client
- Quote verification on the server
- Vague-term flagging with the reason each term is ambiguous
- Editable draft brief, deliverables checklist and client questions (questions ranked high/medium/low)
- Copy for each part and "Copy everything"
- Rule-based fallback, input limit, simple rate limit, no storage of requests
- Responsive layout, light and dark mode, keyboard focus styles

## Technology
Python, Flask, Gunicorn, `requests` (LLM API call), vanilla HTML/CSS/JavaScript.

## Planned Round 3 improvements
1. Click a point to highlight its quote inside the original request
2. Rank questions by how much each one blocks the work (scope, deadline, content, definition of done)
3. Paste the client's reply and move matching Missing / Unclear points to Confirmed with the new quote

## Use of AI tools
AI assistance (Claude) was used to help plan and write this code, and optionally for the
analysis step at runtime. The author reviewed and tested the result.
