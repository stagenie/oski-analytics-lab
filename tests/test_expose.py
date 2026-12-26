from odoo.tests import TransactionCase, tagged
from odoo.fields import Command


@tagged('post_install', '-at_install')
class TestExpose(TransactionCase):

    def test_record_rule_cloisonne_societe(self):
        company_b = self.env['res.company'].create({'name': 'Société B OSki'})
        user_b = self.env['res.users'].create({
            'name': 'User B OSki',
            'login': 'user_b_oski',
            'company_id': company_b.id,
            'company_ids': [Command.set([company_b.id])],
            'group_ids': [Command.link(self.env.ref('base.group_user').id)],
        })
        Report = self.env['sale.margin.report']
        # Société B n'a aucune donnée : aucune ligne ne doit être visible.
        visible_b = Report.with_user(user_b).with_context(
            allowed_company_ids=[company_b.id]).search([])
        self.assertFalse(visible_b,
            "user B (société B) ne doit voir AUCUNE ligne de la société A")
        self.assertTrue(Report.search([]), "admin voit les lignes")

    def test_rule_is_global(self):
        rule = self.env.ref('oski_analytics_lab.sale_margin_report_comp_rule')
        # Odoo 20 : ir.access sans groupe = restriction (s'applique à tous, ET).
        self.assertEqual(rule._name, 'ir.access')
        self.assertFalse(rule.group_id)
        self.assertEqual(rule.operation, 'r')
