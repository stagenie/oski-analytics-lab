from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestQwebReport(TransactionCase):

    def test_action_report_existe(self):
        # L'action est correctement déclarée : câblage de base.
        act = self.env.ref('oski_analytics_lab.action_report_margin')
        self.assertEqual(act.model, 'sale.margin.report')
        self.assertEqual(act.report_type, 'qweb-pdf')
        self.assertEqual(act.report_name, 'oski_analytics_lab.top10_marge')

    def test_report_values_top10(self):
        # Le report model alimente le report global : données viennent de
        # _get_report_values, pas de docids.
        vals = self.env[
            'report.oski_analytics_lab.top10_marge'
        ]._get_report_values([])
        self.assertIn('lignes', vals)
        self.assertTrue(vals['lignes'], "Le top-10 doit être non vide")
        self.assertLessEqual(len(vals['lignes']), 10)

    def test_render_html_non_vide(self):
        # Le rendu fonctionne sans wkhtmltopdf — passer l'action record,
        # pas act.report_name (fragile avant commit).
        act = self.env.ref('oski_analytics_lab.action_report_margin')
        html, fmt = self.env['ir.actions.report']._render_qweb_html(act, [])
        self.assertTrue(html, "Le HTML rendu ne doit pas être vide")
        self.assertEqual(fmt, 'html')
        # Le HTML contient le nom du premier client du top-10.
        top = self.env['sale.margin.report'].search(
            [], order='margin desc', limit=1,
        )
        if top and top.partner_id.name:
            html_text = html.decode() if isinstance(html, bytes) else html
            self.assertIn(top.partner_id.name, html_text)
