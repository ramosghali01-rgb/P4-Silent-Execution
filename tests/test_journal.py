import csv
import os
import tempfile
import unittest

from journal import log_event, export_journal


class TestJournal(unittest.TestCase):

    def test_log_event_ajoute_une_entree(self):
        journal = []
        log_event(journal, "blocage", "F01", "changement d'état")
        self.assertEqual(len(journal), 1)
        self.assertEqual(journal[0]["action"], "blocage")
        self.assertEqual(journal[0]["file_id"], "F01")
        self.assertIn("time", journal[0])

    def test_export_csv(self):
        journal = []
        log_event(journal, "blocage", "F01", "changement d'état")
        log_event(journal, "blocage", "F01", "aucun changement")

        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "journal.csv")
            export_journal(journal, path)
            with open(path, encoding="utf-8-sig", newline="") as file:
                rows = list(csv.DictReader(file))

        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1]["result"], "aucun changement")


if __name__ == "__main__":
    unittest.main()