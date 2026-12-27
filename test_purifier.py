import unittest
from dataclasses import replace

from purifier import AUTO, MANUAL, Reply, verify


class TestReadback(unittest.TestCase):
    def setUp(self):
        self.reply = Reply("query", 8, MANUAL, 1, True, True)

    def test_old_codes_all_report_low(self):
        results = [verify(level, 7, self.reply) for level in "低中高"]
        self.assertEqual(results, ["吻合", "不符", "不符"])

    def test_numbered_levels(self):
        for speed, level in enumerate("低中高", 1):
            with self.subTest(level=level):
                self.assertEqual(verify(level, 7, replace(self.reply, speed=speed)), "吻合")

    def test_mode_and_speed_must_both_match(self):
        auto = replace(self.reply, mode=AUTO, speed=127)
        self.assertEqual(verify("自动", 7, auto), "吻合")
        self.assertEqual(verify("自动", 7, replace(auto, mode=MANUAL)), "不符")
        self.assertEqual(verify("自动", 7, replace(auto, speed=1)), "不符")
        self.assertEqual(verify("低", 7, replace(auto, speed=1)), "不符")

    def test_missing_or_unreliable_evidence(self):
        self.assertEqual(verify("低", 7, None), "未确认")
        for change in (
            {"source": "set"}, {"source": "cache"}, {"source": "push"},
            {"sequence": 7}, {"sequence": 6}, {"available": False},
            {"powered": False}, {"speed": True}, {"mode": None},
        ):
            with self.subTest(change=change):
                self.assertEqual(verify("低", 7, replace(self.reply, **change)), "未确认")

    def test_unknown_choice(self):
        with self.assertRaises(ValueError):
            verify("未知", 7, self.reply)


if __name__ == "__main__":
    unittest.main()
