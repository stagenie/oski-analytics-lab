# Ch.05 — Premier modèle SQL maison : marge par ligne de vente.
# Contraste avec Ch.04 : ici un init() + CREATE VIEW crée une VRAIE vue
# PostgreSQL persistante (table_kind == View), inspectable en psql.
from odoo.tests import TransactionCase, tagged
from odoo.tools import sql


@tagged('post_install', '-at_install')
class TestMarginModel(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Report = self.env['sale.margin.report']

    def test_margin_model_is_sql_view(self):
        # _auto=False : modèle adossé à une vue, pas une table ORM.
        self.assertFalse(self.Report._auto)
        # Contraste Ch.04 : init()+CREATE VIEW => objet PostgreSQL réel de type View.
        self.assertEqual(sql.table_kind(self.env.cr, 'sale_margin_report'), sql.TableKind.View)

    def test_margin_view_populated(self):
        rows = self.Report.search([])
        self.assertTrue(rows)

    def test_margin_is_subtotal_minus_cost(self):
        # Cohérence ligne à ligne : marge = HT - coût (à la précision flottante près).
        r = self.Report.search([], limit=1)
        self.assertAlmostEqual(r.margin, r.price_subtotal - r.cost_total, places=2)

    def test_fields_are_readonly(self):
        # Un état d'analyse ne s'écrit jamais : tous les champs sont readonly.
        for fname in ('order_id', 'product_id', 'price_subtotal', 'cost_total', 'margin'):
            self.assertTrue(self.Report._fields[fname].readonly, fname)
