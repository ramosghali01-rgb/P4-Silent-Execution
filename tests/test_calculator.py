import unittest

from calculator import calculate


class TestCalculator(unittest.TestCase):

    def test_operations_de_base(self):
        self.assertEqual(calculate("2+3*4"), "14")
        self.assertEqual(calculate("(2+3)*4"), "20")
        self.assertEqual(calculate("-3+1"), "-2")

    def test_division(self):
        self.assertEqual(calculate("10/4"), "2.5")
        self.assertEqual(calculate("6/3"), "2")
        self.assertEqual(calculate("0.1+0.2"), "0.3")

    def test_division_par_zero(self):
        self.assertEqual(calculate("5/0"), "Erreur : division par zéro")

    def test_expression_invalide(self):
        self.assertEqual(calculate("2+"), "Erreur : expression invalide")

    def test_code_python_refuse(self):
        # Sécurité : la calculatrice n'exécute jamais de code Python
        self.assertEqual(calculate("__import__('os')"),
                         "Erreur : expression invalide")


if __name__ == "__main__":
    unittest.main()