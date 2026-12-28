import os
import unittest

from profile_sim import (
    count_entries,
    load_scenario,
    missing_categories,
    simulate_profile_read,
)

SCENARIOS = os.path.join(os.path.dirname(__file__), "..", "scenarios")


class TestProfileSim(unittest.TestCase):

    def test_categorie_absente_compte_zero(self):
        profile = {"credentials": [{}, {}], "history": [{}]}
        counts = count_entries(profile)
        self.assertEqual(counts, {"credentials": 2, "cookies": 0, "history": 1})
        self.assertEqual(missing_categories(profile), ["cookies"])

    def test_journal_une_ligne_par_categorie(self):
        journal = []
        simulate_profile_read({"credentials": [{}]}, journal)
        self.assertEqual(len(journal), 3)
        self.assertEqual(journal[1]["file_id"], "cookies")
        self.assertEqual(journal[1]["result"], "catégorie absente")

    def test_scenario2_sans_cookies(self):
        scenario = load_scenario(os.path.join(SCENARIOS, "scenario2.json"))
        counts = count_entries(scenario["profile"])
        self.assertEqual(counts["cookies"], 0)
        self.assertEqual(counts["credentials"], 2)
        self.assertEqual(counts["history"], 3)


if __name__ == "__main__":
    unittest.main()