# Ch.07 — UNION & modèles composites : un seul état pour deux flux.
# sale.flow.report assemble devis (draft/sent) et commandes (sale) par
# UNION ALL, discriminés par flow_type, avec un id fabriqué (ROW_NUMBER)
# car les id natifs des sources ne peuvent servir de clé sur un composite.
from odoo.tests import TransactionCase, tagged
from odoo.tools.sql import table_kind, TableKind


@tagged('post_install', '-at_install')
class TestFlowModel(TransactionCase):

    def setUp(self):
        super().setUp()
        self.Flow = self.env['sale.flow.report']

    def test_flow_is_sql_view(self):
        # Comme sale.margin.report : vraie vue persistante, pas une table ORM.
        self.assertFalse(self.Flow._auto)
        self.assertEqual(table_kind(self.env.cr, self.Flow._table), TableKind.View)

    def test_union_discriminator(self):
        # Les deux flux sont présents, chacun étiqueté par flow_type.
        kinds = set(self.Flow.search([]).mapped('flow_type'))
        self.assertEqual({'quotation', 'order'}, kinds)

    def test_fabricated_id_is_unique(self):
        # ROW_NUMBER fabrique une clé unique : aucun id en collision ni nul,
        # là où réutiliser sale_order.id casserait dès que les sources se recouvrent.
        rows = self.Flow.search([])
        ids = rows.mapped('id')
        self.assertTrue(all(ids))
        self.assertEqual(len(ids), len(set(ids)))

    def test_union_all_keeps_every_order(self):
        # UNION ALL ne dédoublonne pas : autant de lignes d'état que de commandes
        # dans les deux flux réunis (devis + commandes confirmées).
        orders = self.env['sale.order'].search_count([
            ('state', 'in', ('draft', 'sent', 'sale')),
        ])
        self.assertEqual(self.Flow.search_count([]), orders)
