from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestReadGroup(TransactionCase):
    """Ch.2 — l'agrégation ORM renvoie des tuples bien formés."""

    def test_ca_par_commercial(self):
        rows = self.env['analytics.lab.probe'].ca_par_commercial()
        # Au moins un groupe (base démo : commandes confirmées présentes)
        self.assertTrue(rows, "Aucun groupe agrégé")
        # 1 dimension + 1 agrégat = tuple de longueur 2
        self.assertEqual(len(rows[0]), 2)
        user, total = rows[0]
        # Dimension M2O = recordset res.users (pas un id brut)
        self.assertEqual(user._name, 'res.users')
        # Agrégat sum = float
        self.assertIsInstance(total, float)

    def test_having_filtre_agregat(self):
        # having sur un seuil très haut -> aucun groupe
        rows = self.env['analytics.lab.probe'].gros_commerciaux(seuil=10**9)
        self.assertFalse(rows)
