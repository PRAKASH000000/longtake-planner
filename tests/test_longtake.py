import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from longtake import beat_seconds, pack_shots, parse_script, plan  # noqa: E402


class TestLongtake(unittest.TestCase):
    def test_parse_visual_split_and_comments(self):
        beats = parse_script("# note\nHello world | wave at camera\n\nBye now")
        self.assertEqual(len(beats), 2)
        self.assertEqual(beats[0]["visual"], "wave at camera")

    def test_tamil_timing_uses_characters(self):
        self.assertGreater(beat_seconds("வணக்கம் நண்பர்களே இன்று நாம் பார்க்கப் போவது"), 1.2)

    def test_packing_respects_limit(self):
        beats = [{"narration": "x", "visual": "", "seconds": 10.0}] * 5
        shots = pack_shots(beats, 30)
        self.assertEqual([len(s["beats"]) for s in shots], [3, 2])
        self.assertFalse(any(s["over_limit"] for s in shots))

    def test_over_limit_beat_flagged(self):
        result = plan("word " * 200, clip_limit=8)
        self.assertTrue(result["warnings"])

    def test_plan_outputs_srt_and_disclosure(self):
        result = plan("One short line.\nAnother short line.", clip_limit=30)
        self.assertEqual(result["shot_count"], 1)
        self.assertIn("00:00:00,000 -->", result["srt"])
        self.assertIn("AI", result["disclosure"]["en"])
        self.assertIn("AI", result["disclosure"]["ta"])
        self.assertIn("red scarf", result["shots"][0]["prompt"])

    def test_empty_script_rejected(self):
        with self.assertRaises(ValueError):
            plan("# only a comment\n")


if __name__ == "__main__":
    unittest.main()
