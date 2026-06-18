from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestAnalysisView(TransactionCase):
    """Ch.3 — la vue analyse pivot/graph sur sale.order est bien déclarée."""

    def test_pivot_action(self):
        # L'action d'analyse existe et cible le modèle métier sale.order.
        act = self.env.ref('oski_analytics_lab.action_sale_pivot')
        self.assertEqual(act.res_model, 'sale.order')
        # view_mode propose pivot ET graph (analyse multi-axes), jamais 'tree' (v19).
        self.assertIn('pivot', act.view_mode)
        self.assertIn('graph', act.view_mode)
        self.assertNotIn('tree', act.view_mode)

    def test_pivot_view_has_measure(self):
        # La vue pivot déclarée porte au moins une mesure (type="measure").
        view = self.env.ref('oski_analytics_lab.view_sale_order_pivot_analysis')
        self.assertEqual(view.type, 'pivot')
        self.assertIn('type="measure"', view.arch)

    def test_search_view_default_group_by(self):
        # La vue search expose un regroupement par commercial (group_by).
        view = self.env.ref('oski_analytics_lab.view_sale_order_search_analysis')
        self.assertEqual(view.type, 'search')
        self.assertIn('group_by', view.arch)
