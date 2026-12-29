import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "process"))
import facts


class Facts(unittest.TestCase):
    def test_where(self):
        self.assertEqual(facts.places("Ex-minister's brother hacked to death in Wgl"), {"wgl"})
        self.assertEqual(facts.places("Two held in Neredmet chain-snatching case"), {"neredmet"})
        self.assertEqual(facts.places("Telangana reports no fresh Nipah cases"), set())

    def test_what(self):
        self.assertTrue({"killing", "death"} <= facts.kinds("Ex-minister's brother hacked to death"))
        self.assertIn("drugs", facts.kinds("OU dropout held for peddling ganja to students"))
        self.assertIn("arrest", facts.kinds("OU dropout held for peddling ganja to students"))

    def test_when(self):
        published = "2026-12-20T10:00:00+00:00"  # a Sunday
        self.assertEqual(facts.event_day("All set for Teppotsavam on Saturday", published), date(2026, 12, 19))
        self.assertEqual(facts.event_day("Accident on Tuesday", published), date(2026, 12, 22))
        self.assertEqual(facts.event_day("Man killed yesterday", published), date(2026, 12, 19))
        self.assertEqual(facts.event_day("Nothing said", published), date(2026, 12, 20))

    def test_who(self):
        found = facts.people("Culprits in Saraiah's brother murder won't be spared: TPCC chief Mahesh Kumar Goud", "",
                             {"saraiah": 3, "once": 1})
        self.assertTrue({"saraiah", "tpcc", "mahesh", "kumar", "goud"} <= found)
        self.assertNotIn("once", found)
        self.assertNotIn("culprits", facts.people("x", "Culprits fled. Police said"))


if __name__ == "__main__":
    unittest.main()
