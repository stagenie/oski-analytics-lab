# Ch.06 — Jointures & dénormalisation : dimensions ramenées dans la vue marge.
# Le SELECT s'enrichit de partner_id / user_id / categ_id / currency_id par
# jointures, sans perdre une ligne (LEFT pour les libellés optionnels).
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestMarginDimensions(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Report = self.env['sale.margin.report']

    def test_dimensions_present_and_readonly(self):
        for fname in ('partner_id', 'user_id', 'categ_id', 'currency_id'):
            self.assertIn(fname, self.Report._fields, fname)
            self.assertTrue(self.Report._fields[fname].readonly, fname)

    def test_dimensions_joined(self):
        # Au moins une ligne porte client, commercial et catégorie résolus.
        r = self.Report.search([('product_id', '!=', False)], limit=1)
        self.assertTrue(r.partner_id)
        self.assertTrue(r.user_id)
        self.assertTrue(r.categ_id)

    def test_left_join_keeps_every_line(self):
        # La dénormalisation ne doit pas réduire le grain : autant de lignes
        # qu'avant l'ajout des dimensions (1 ligne d'état = 1 ligne de commande).
        lines = self.env['sale.order.line'].search_count([
            ('display_type', '=', False),
            ('product_id', '!=', False),
        ])
        self.assertEqual(self.Report.search_count([]), lines)
