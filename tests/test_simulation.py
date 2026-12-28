import os
import unittest

from profile_sim import load_scenario
from registry import create_registry, unavailable_count
from silent_execution import log_block, log_restore, run_simulation

SCENARIOS = os.path.join(os.path.dirname(__file__), "..", "scenarios")


class TestSimulation(unittest.TestCase):

    def test_scenario1_blocage_puis_restauration(self):
        scenario = load_scenario(os.path.join(SCENARIOS, "scenario1.json"))
        result = run_simulation(scenario)
        self.assertEqual(result["before"], 0)
        self.assertEqual(result["after_incident"], 5)
        self.assertEqual(result["after_restore"], 0)
        self.assertTrue(result["restored_ok"])

    def test_scenario2_categorie_absente(self):
        scenario = load_scenario(os.path.join(SCENARIOS, "scenario2.json"))
        result = run_simulation(scenario)
        self.assertEqual(result["missing"], ["cookies"])
        self.assertEqual(result["counts"]["cookies"], 0)

    def test_audit_f01_deux_tentatives_un_seul_fichier(self):
        registry = create_registry(["F01"])
        journal = []

        log_block(registry, journal, "F01")
        self.assertEqual(unavailable_count(registry), 1)

        log_block(registry, journal, "F01")
        self.assertEqual(unavailable_count(registry), 1)

        log_restore(registry, journal, "F01")
        self.assertEqual(unavailable_count(registry), 0)

        # Le journal prouve que la 2e tentative n'a rien changé
        self.assertIn("disponible -> bloqué", journal[0]["result"])
        self.assertIn("aucun changement", journal[1]["result"])
        self.assertIn("bloqué -> disponible", journal[2]["result"])


if __name__ == "__main__":
    unittest.main()