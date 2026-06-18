from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestDashboard(TransactionCase):

    def test_dashboard_action_exists(self):
        """L'action du cockpit existe et pointe board.board en mode form."""
        action = self.env.ref('oski_analytics_lab.action_analytics_dashboard')
        self.assertEqual(action.res_model, 'board.board')
        self.assertEqual(action.view_mode, 'form')
        self.assertTrue(action.view_id, "L'action doit référencer une vue board explicite.")
        self.assertEqual(action.usage, 'menu')

    def test_dashboard_view_parseable(self):
        """La vue board est parseable et contient les actions assemblées."""
        action = self.env.ref('oski_analytics_lab.action_analytics_dashboard')
        res = self.env['board.board'].get_view(action.view_id.id, 'form')
        self.assertIn('arch', res)
        # js_class="board" est injecté à la volée par _arch_preprocessing
        self.assertIn('<board', res['arch'])
        # Le board contient au moins une action assemblée (board non vide)
        self.assertIn('action', res['arch'])
