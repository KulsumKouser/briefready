"""Automated tests for BriefReady. Run from the project folder with:  py -m unittest -v

Each test is one sample request or edge case. The expected results are written next to it,
so the same cases are described in TESTING.md.
"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.pop("ANTHROPIC_API_KEY", None)
import app  # noqa: E402

BAKERY = ("Hi, I need a modern website for my bakery, simple but nice. It should be ready ASAP. "
          "I want people to be able to order cakes online if possible. I will send the photos later. "
          "Budget is around Rs 25,000.")
PET = ("We want an app like Uber but for pet grooming. It should be fast and easy to use. Launch before Diwali. "
       "We have some investors waiting, so it needs to look premium. Android and iOS both.")
POSTER = ("Need a poster for our college fest. Something creative and eye-catching, you know the vibe. "
          "Should have the logo and sponsors. Needed in 3 days. Budget is \u20b92,000.")
DETAILED = ("Build a 5 page website for our dental clinic by 15 January. Budget is Rs 40,000. "
            "We will provide the photos and text. The target users are patients. It must work on mobile and desktop. "
            "The goal is to increase appointments. Dr Rao gives final approval.")


class Base(unittest.TestCase):
    def setUp(self):
        app._HITS.clear()
        self.c = app.app.test_client()

    def analyze(self, text):
        r = self.c.post("/analyze", json={"text": text})
        return r.status_code, r.get_json()

    def labels(self, data, label):
        return [i for i in data["items"] if i["label"] == label]

    def has(self, data, label, needle):
        return any(needle.lower() in i["text"].lower() for i in data["items"] if i["label"] == label)


class SampleRequests(Base):
    def test_01_bakery(self):
        code, d = self.analyze(BAKERY)
        self.assertEqual(code, 200)
        self.assertTrue(self.has(d, "confirmed", "website"))
        self.assertTrue(self.has(d, "confirmed", "Rs 25,000"))
        self.assertTrue(self.has(d, "unclear", "ordering"))          # hedged with "if possible"
        self.assertTrue(self.has(d, "missing", "deadline"))
        self.assertEqual(d["readiness"]["confirmed"], 3)
        self.assertEqual(d["questions"][0]["topic"], "deadline")      # ASAP blocks the most

    def test_02_pet_app(self):
        code, d = self.analyze(PET)
        self.assertEqual(code, 200)
        self.assertTrue(self.has(d, "confirmed", "app"))
        self.assertTrue(self.has(d, "confirmed", "time frame"))
        self.assertTrue(self.has(d, "confirmed", "Platform: Android"))
        self.assertFalse(any(i["quote"].lower() == "some" for i in d["items"]))   # "some investors" is not vague
        self.assertTrue(any(i["quote"].lower() == "premium" for i in d["items"]))

    def test_03_poster(self):
        code, d = self.analyze(POSTER)
        self.assertTrue(self.has(d, "confirmed", "poster"))
        self.assertTrue(self.has(d, "confirmed", "2,000"))
        self.assertTrue(self.has(d, "confirmed", "time frame"))
        self.assertTrue(any("creative" in i["quote"].lower() for i in d["items"]))

    def test_04_detailed_request_is_nearly_ready(self):
        code, d = self.analyze(DETAILED)
        self.assertGreaterEqual(d["readiness"]["confirmed"], 7)
        self.assertTrue(self.has(d, "confirmed", "5 page"))
        self.assertLessEqual(len(self.labels(d, "missing")), 2)

    def test_05_hedge_only_affects_its_clause(self):
        code, d = self.analyze("I need a website, and a blog if possible.")
        self.assertTrue(self.has(d, "confirmed", "website is requested"))
        self.assertTrue(self.has(d, "unclear", "blog"))

    def test_06_quantity_words(self):
        _, a = self.analyze("We want some pages about our team and a contact form.")
        _, b = self.analyze("We want a website and have some investors waiting.")
        self.assertTrue(any(i["quote"].lower() == "some" for i in a["items"]))
        self.assertFalse(any(i["quote"].lower() == "some" for i in b["items"]))

    def test_07_multiline_and_spacing(self):
        text = "I need a logo.\n\nBudget:   Rs 5,000\nneeded   by 20 March"
        code, d = self.analyze(text)
        self.assertEqual(code, 200)
        for i in d["items"]:
            if i["start"] >= 0:
                self.assertEqual(text[i["start"]:i["end"]].split(), i["quote"].split())

    def test_08_unicode_and_emoji(self):
        text = "I need a website \U0001F600 for my caf\u00e9, budget \u20b95,000."
        code, d = self.analyze(text)
        self.assertEqual(code, 200)
        self.assertTrue(self.has(d, "confirmed", "website"))
        for i in d["items"]:
            if i["start"] >= 0:
                self.assertEqual(text[i["start"]:i["end"]].split(), i["quote"].split())

    def test_09_every_quote_exists_in_the_request(self):
        for text in (BAKERY, PET, POSTER, DETAILED):
            _, d = self.analyze(text)
            for i in d["items"]:
                if i["quote"]:
                    self.assertIn(app.norm(i["quote"]), app.norm(text))


class BadInput(Base):
    def test_10_too_short(self):
        self.assertEqual(self.analyze("hi")[0], 400)

    def test_11_empty_and_missing(self):
        self.assertEqual(self.analyze("")[0], 400)
        self.assertEqual(self.c.post("/analyze", json={}).status_code, 400)
        self.assertEqual(self.c.post("/analyze", data="not json", content_type="text/plain").status_code, 400)
        self.assertEqual(self.c.post("/analyze", json={"text": 12345}).status_code, 400)
        self.assertEqual(self.c.post("/analyze", json={"text": None}).status_code, 400)

    def test_12_length_limit(self):
        self.assertEqual(self.analyze("I need a website. " * 222)[0], 200)      # about 4000 characters
        code, d = self.analyze("x" * 4001)
        self.assertEqual(code, 400)
        self.assertIn("error", d)

    def test_11b_wrong_json_shapes(self):
        for body in ([1, 2], "just a string", 42, [{"text": "x"}]):
            self.assertEqual(self.c.post("/analyze", json=body).status_code, 400)
            self.assertEqual(self.c.post("/reply", json=body).status_code, 400)
        for items in ("nope", {"a": 1}, [1, "x", None], 5):
            r = self.c.post("/reply", json={"text": BAKERY, "reply": "budget is Rs 1", "items": items})
            self.assertEqual(r.status_code, 400)
        r = self.c.post("/reply", json={"text": BAKERY, "reply": "budget is Rs 1", "replies": "oops", "items": []})
        self.assertEqual(r.status_code, 400)

    def test_13_only_punctuation_and_numbers(self):
        for text in ("!!!!!!!!!!!!", "1234567890123", "......\n\n......"):
            code, d = self.analyze(text)
            self.assertEqual(code, 200)
            self.assertEqual(d["readiness"]["confirmed"], 0)

    def test_14_html_is_kept_as_text(self):
        code, d = self.analyze("<script>alert(1)</script> I need a website for my shop")
        self.assertEqual(code, 200)
        self.assertTrue(self.has(d, "confirmed", "website"))

    def test_15_rate_limit(self):
        for _ in range(60):
            self.assertEqual(self.analyze(BAKERY)[0], 200)
        self.assertEqual(self.analyze(BAKERY)[0], 429)

    def test_16_same_request_twice_gives_same_result(self):
        _, a = self.analyze(BAKERY)
        _, b = self.analyze(BAKERY)
        self.assertEqual(a, b)


class ClientReply(Base):
    maxDiff = None

    def reply(self, orig, items, reply, replies=()):
        r = self.c.post("/reply", json={"text": orig, "replies": list(replies), "reply": reply, "items": items})
        return r.status_code, r.get_json()

    def test_20_reply_settles_open_points(self):
        _, d = self.analyze(BAKERY)
        code, r = self.reply(BAKERY, d["items"],
                             "Ordering is not needed for now. The deadline is 20 December. It will have 5 pages. "
                             "By modern I mean clean and light colours like apple.com.")
        self.assertEqual(code, 200)
        self.assertTrue(self.has(r, "confirmed", "ordering is not required"))
        self.assertTrue(self.has(r, "confirmed", "time frame"))
        self.assertTrue(self.has(r, "confirmed", "5 pages"))
        self.assertTrue(self.has(r, "confirmed", "clarified"))
        self.assertGreater(r["readiness"]["confirmed"], d["readiness"]["confirmed"])

    def test_21_yes_answer(self):
        _, d = self.analyze(BAKERY)
        _, r = self.reply(BAKERY, d["items"], "Yes, we definitely want ordering.")
        self.assertTrue(self.has(r, "confirmed", "ordering is requested"))

    def test_22_conflict_is_flagged_not_overwritten(self):
        _, d = self.analyze(BAKERY)
        _, r = self.reply(BAKERY, d["items"], "Actually the budget is Rs 30,000.")
        self.assertTrue(any(c["kind"] == "conflict" for c in r["changes"]))
        self.assertTrue(self.has(r, "confirmed", "Rs 25,000"))               # old value kept
        self.assertEqual(r["questions"][0]["topic"], "conflict")             # asked first

    def test_23_same_reply_twice_changes_nothing_new(self):
        _, d = self.analyze(BAKERY)
        text = "Ordering is not needed. The deadline is 20 December. Budget is Rs 30,000."
        _, r1 = self.reply(BAKERY, d["items"], text)
        _, r2 = self.reply(BAKERY, r1["items"], text, [text])
        self.assertEqual(len(r1["items"]), len(r2["items"]))
        self.assertEqual(r2["changes"], [])

    def test_24_reply_with_no_answers(self):
        _, d = self.analyze(BAKERY)
        code, r = self.reply(BAKERY, d["items"], "ok will think about it")
        self.assertEqual(code, 200)
        self.assertEqual(r["changes"], [])

    def test_25_reply_errors(self):
        _, d = self.analyze(BAKERY)
        self.assertEqual(self.reply(BAKERY, d["items"], "")[0], 400)
        self.assertEqual(self.reply("hi", [], "some reply here")[0], 400)
        self.assertEqual(self.reply(BAKERY, [], "some reply here")[0], 400)
        self.assertEqual(self.reply(BAKERY, d["items"], "x" * 4001)[0], 400)

    def test_26_tampered_items_are_downgraded(self):
        fake = [{"label": "confirmed", "category": "budget", "text": "fake budget",
                 "quote": "words the client never wrote", "source": "request"}]
        code, r = self.reply(BAKERY, fake, "thanks a lot")
        self.assertEqual(code, 200)
        self.assertEqual(r["items"][0]["label"], "unclear")
        self.assertEqual(r["items"][0]["quote"], "")

    def test_27_new_feature_in_reply(self):
        _, d = self.analyze(BAKERY)
        _, r = self.reply(BAKERY, d["items"], "Please also add a gallery.")
        self.assertTrue(self.has(r, "confirmed", "gallery"))


class Ranking(Base):
    def test_30_top_three_are_ask_first_and_sorted(self):
        _, d = self.analyze(BAKERY)
        q = d["questions"]
        self.assertEqual([x["rank"] for x in q], list(range(1, len(q) + 1)))
        self.assertEqual([x["impact"] for x in q], sorted((x["impact"] for x in q), reverse=True))
        self.assertEqual(sum(1 for x in q if x["ask_first"]), 3)

    def test_31_style_words_are_merged_into_one_question(self):
        _, d = self.analyze(BAKERY)
        self.assertEqual(sum(1 for x in d["questions"] if x["topic"] == "style"), 1)

    def test_32_no_duplicate_deadline_question(self):
        _, d = self.analyze(BAKERY)
        self.assertEqual(sum(1 for x in d["questions"] if x["topic"] == "deadline"), 1)

    def test_33_fast_does_not_ask_for_date_when_a_date_exists(self):
        _, d = self.analyze(PET)
        self.assertFalse(any(x["topic"] == "deadline" for x in d["questions"]))


class AIMode(Base):
    """The AI path, with the model call replaced by a fake that tries to invent evidence."""

    def setUp(self):
        super().setUp()
        self._call, self._key = app.call_llm, os.environ.get("ANTHROPIC_API_KEY")
        os.environ["ANTHROPIC_API_KEY"] = "test"

    def tearDown(self):
        app.call_llm = self._call
        os.environ.pop("ANTHROPIC_API_KEY", None)

    def test_40_invented_quote_is_downgraded(self):
        app.call_llm = lambda t: {"items": [
            {"label": "confirmed", "category": "deadline", "text": "Due Friday", "quote": "by next Friday"},
            {"label": "confirmed", "category": "deliverable", "name": "Website", "text": "Website", "quote": "a modern website"}],
            "questions": [{"question": "Which pages do you need?", "priority": "high"}]}
        _, d = self.analyze(BAKERY)
        self.assertEqual(d["mode"], "ai")
        fake = [i for i in d["items"] if i["text"] == "Due Friday"][0]
        self.assertEqual(fake["label"], "unclear")
        real = [i for i in d["items"] if i["text"] == "Website"][0]
        self.assertEqual(real["label"], "confirmed")

    def test_41_model_failure_falls_back_to_rules(self):
        def boom(t):
            raise RuntimeError("model down")
        app.call_llm = boom
        code, d = self.analyze(BAKERY)
        self.assertEqual(code, 200)
        self.assertEqual(d["mode"], "rules")
        self.assertTrue(d["note"])

    def test_42_garbage_from_model_falls_back(self):
        app.call_llm = lambda t: {"items": "not a list", "questions": 5}
        code, d = self.analyze(BAKERY)
        self.assertEqual(code, 200)
        self.assertEqual(d["mode"], "rules")


class Pages(Base):
    def test_50_home_and_health(self):
        self.assertEqual(self.c.get("/").status_code, 200)
        self.assertEqual(self.c.get("/health").get_json(), {"status": "ok"})
        self.assertEqual(self.c.get("/nope").status_code, 404)


if __name__ == "__main__":
    unittest.main(verbosity=2)
