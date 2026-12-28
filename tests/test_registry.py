import unittest

from registry import create_registry, block_file, restore_file, unavailable_count


class TestRegistry(unittest.TestCase):

    def test_f01_double_blocage_puis_restauration(self):
        registry = create_registry(["F01"])
        self.assertEqual(unavailable_count(registry), 0)

        # 1re tentative : l'état change
        self.assertTrue(block_file(registry, "F01"))
        self.assertEqual(unavailable_count(registry), 1)

        # 2e tentative sur le même fichier : aucun changement
        self.assertFalse(block_file(registry, "F01"))
        self.assertEqual(unavailable_count(registry), 1)

        # Restauration : retour à l'état initial
        self.assertTrue(restore_file(registry, "F01"))
        self.assertEqual(unavailable_count(registry), 0)
        self.assertEqual(registry["F01"], "disponible")

    def test_fichier_inconnu(self):
        registry = create_registry(["F01"])
        self.assertFalse(block_file(registry, "F99"))
        self.assertEqual(unavailable_count(registry), 0)


if __name__ == "__main__":
    unittest.main()