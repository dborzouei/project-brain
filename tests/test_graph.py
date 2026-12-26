import unittest
from project_brain.archive import match
from project_brain.viewer import render


def msg(text, role="user"):
    return {"role": role, "text": text}


def sample():
    return {k:dict(id=k,thread="base",parent=p,mode="verbatim",**msg(t,r))
            for k,p,t,r in [("a",None,"سؤال","user"),("b","a","پاسخ","assistant"),
                            ("c","b","بعدی","user")]}


class Graph(unittest.TestCase):
    def test_inference(self):
        rows = sample()
        data = dict(history=[rows["a"], rows["b"]], incoming=msg("جایگزین"))
        self.assertEqual(match(rows,data)["action"], "fork")
        data["incoming"] = msg("بعدی")
        self.assertEqual(match(rows,data)["action"], "replay")
        data.update(history=[msg("پاسخ","assistant"),msg("بعدی")], incoming=msg("جواب","assistant"))
        self.assertEqual(match(rows,data)["action"], "reply")
        self.assertEqual(match(rows,dict(data,new_thread=True))["action"], "continue")

    def test_repeated_and_unknown(self):
        rows = sample()
        data = dict(history=[msg("بعدی")], incoming=msg("دیگر"))
        self.assertEqual(match(rows,data)["action"],"ambiguous")
        data["history"] = [msg("سؤال"),msg("پاسخ","assistant")]
        rows["b2"] = dict(rows["b"],id="b2",thread="branch")
        self.assertEqual(match(rows,data)["action"],"ambiguous")
        data["history"][1]["role"] = "user"
        self.assertEqual(match(rows,data)["action"],"unknown")
        self.assertEqual(match(rows,dict(data,history=[]))["action"],"unknown")

    def test_draft_not_sufficient(self):
        rows = sample()
        rows["b"]["mode"] = "draft"
        self.assertEqual(match(rows,dict(history=[msg("سؤال"),msg("پاسخ","assistant")],
                                        incoming=msg("دیگر")))["action"], "ambiguous")

    def test_escaped(self):
        s = render(dict(name="</script><script>bad()", messages={}, records={}))
        self.assertNotIn("<script>bad()",s)
        self.assertNotIn("__GRAPH_DATA__",s)

    def test_short_replay_needs_confirmation(self):
        data = dict(history=[msg("سؤال")], incoming=msg("پاسخ", "assistant"))
        self.assertEqual(match(sample(), data)["action"], "ambiguous")
        with self.assertRaises(ValueError):
            match(sample(), dict(data,new_thread="false"))

    def test_unverified_child_is_not_delivery(self):
        rows = sample()
        data = dict(history=[msg("سؤال"), msg("پاسخ", "assistant")], incoming=msg("بعدی"))
        for mode in ("draft", "redacted", "summary"):
            rows["c"]["mode"] = mode
            result = match(rows, data)
            self.assertEqual((result["action"], result["reason"]), ("ambiguous", "unverified_child"))
