# Ch.08 — Paramétrer l'état : champ calculé non stocké + axes de pilotage.
# margin_rate (taux de marge %) est calculé en Python APRÈS la requête — il ne
# vit PAS dans la vue SQL, contrairement à margin (colonne SQL agrégeable). Les
# champs date_order / company_id exposés permettent à l'utilisateur de filtrer
# (période, société) sans toucher au SQL.
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestParams(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Report = self.env['sale.margin.report']

    def test_margin_rate_computed(self):
        # Taux = 100 × marge / total HT, cohérent ligne à ligne.
        r = self.Report.search([('price_subtotal', '>', 0)], limit=1)
        self.assertTrue(r)
        self.assertAlmostEqual(r.margin_rate, 100.0 * r.margin / r.price_subtotal, 2)

    def test_margin_rate_not_stored(self):
        # Champ calculé Python : aucune colonne dans la vue SQL (store=False).
        # C'est ce qui le distingue de margin, mesure SQL agrégeable en pivot.
        self.assertFalse(self.Report._fields['margin_rate'].store)
        self.assertTrue(self.Report._fields['margin'].store)

    def test_margin_rate_zero_without_subtotal(self):
        # Garde anti-division par zéro : pas de total HT → taux nul, pas d'erreur.
        rate = self.Report.new({'margin': 10.0, 'price_subtotal': 0.0}).margin_rate
        self.assertEqual(rate, 0.0)

    def test_pilot_fields_present_and_readonly(self):
        # Axes de pilotage exposés : période (date_order) et société (company_id).
        for fname in ('date_order', 'company_id'):
            self.assertIn(fname, self.Report._fields, fname)
            self.assertTrue(self.Report._fields[fname].readonly, fname)
