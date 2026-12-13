# Testing notes

Product: BriefReady (Team CodiFy). Tested on the final code before submission.

## 1. Automated tests (33): `py -m unittest -v`
All 33 pass. Each test is one sample request or edge case.

| ID | Case | Expected result | Result |
| --- | --- | --- | --- |
| 01 | Bakery request ("modern website, ASAP, order online if possible, Rs 25,000") | Website and budget confirmed; ordering unclear; deadline missing; 3 of 9 details; first question about the date | Pass |
| 02 | Pet-grooming app request | App, time frame and Android confirmed; "some investors" not flagged; "premium" flagged | Pass |
| 03 | College poster request | Poster, budget and "in 3 days" confirmed; "creative" flagged | Pass |
| 04 | Detailed request (5 pages, date, budget, users, goal, approver) | At least 7 of 9 details confirmed, at most 2 missing | Pass |
| 05 | "a website, and a blog if possible" | Website confirmed, blog unclear | Pass |
| 06 | "some pages" vs "some investors" | Only the first is flagged | Pass |
| 07 | Multi-line text with extra spaces | Highlight positions match the quotes | Pass |
| 08 | Unicode, emoji and the rupee sign | Works; positions match | Pass |
| 09 | Every quote exists in the request | True for all four sample requests | Pass |
| 10-11 | Too short, empty, missing field, non-JSON, number, null | Clear 400 message | Pass |
| 11b | JSON of the wrong shape (list, string, number); bad items or replies | 400, never a server error (this test found and fixed a crash) | Pass |
| 12 | 4000 and 4001 characters | Accepted / rejected with a message | Pass |
| 13 | Only punctuation or only digits | No crash, 0 details confirmed | Pass |
| 14 | HTML such as a script tag in the request | Treated as plain text | Pass |
| 15 | 61 requests from one connection | The 61st gets 429 | Pass |
| 16 | Same request twice | Identical result | Pass |
| 20 | Reply settles points (not needed, date, 5 pages, "by modern I mean...") | Points confirmed from the reply; readiness rises | Pass |
| 21 | Reply "Yes, we definitely want ordering" | Ordering becomes requested | Pass |
| 22 | Reply with a different budget | Conflict flagged, old value kept, conflict question ranks first | Pass |
| 23 | Same reply applied twice | No duplicates, no new changes | Pass |
| 24 | Reply that answers nothing | No changes, no crash | Pass |
| 25 | Reply errors (empty, no brief, too long) | 400 with a message | Pass |
| 26 | Items sent back with an invented quote | Downgraded to Unclear, quote removed | Pass |
| 27 | Reply that adds "a gallery" | New feature confirmed | Pass |
| 30 | Question ranking | Sorted by impact, ranks 1..n, exactly 3 "ask first" | Pass |
| 31 | Several style words | Merged into one question | Pass |
| 32 | Deadline missing and "ASAP" present | One deadline question, not two | Pass |
| 33 | "fast" when a date exists | No date question | Pass |
| 40 | AI mode: model invents a quote | Downgraded to Unclear | Pass |
| 41 | AI mode: model call fails | Falls back to rules, with a note | Pass |
| 42 | AI mode: model returns garbage | Falls back to rules | Pass |
| 50 | Home page, /health, unknown page | 200, ok, 404 | Pass |

## 2. End-to-end browser checks (11): `py tests/browser_test.py`
Run in headless Chromium against the local server; all 11 pass. They cover the empty state, an empty submit,
a double click on Create brief, the evidence highlights, click-to-select, the three "ask first" cards, the
reply update, the conflict flag, a page refresh, Clear, and a check for JavaScript errors. A second run
simulated a 502 error and a dropped connection: the page shows a friendly message and the button works again.

## 3. Manual checklist on the live link (done in a private window)
- [ ] Live link opens without signing in, including on a phone
- [ ] Each of the three examples creates a brief
- [ ] Click a highlight and a point: they connect
- [ ] Questions tab shows three "Ask these first" cards
- [ ] Paste the reply from the README into Client reply: points settle and a conflict is flagged
- [ ] Refresh the page: the results are still there; Clear removes them
- [ ] Copy everything and Download .txt work

## 4. Bugs found by testing and fixed
- A JSON body that was a list or string crashed the server (500); now returns a clear 400.
- "some investors" was flagged as vague; quantity words now count only before countable things.
- Applying the same reply twice added a duplicate feature; fixed and covered by a test.
- Results were lost on refresh; now kept in the browser session.
- A slow free host looked like a hang; the page now explains that it is waking up.

## 5. Known gaps (not tested or not supported)
English only; very indirect replies are not understood; the AI mode is not enabled on the live link.
