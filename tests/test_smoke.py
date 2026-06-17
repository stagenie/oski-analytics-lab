from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestAnalyticsLabSmoke(TransactionCase):
    """Genèse Ch.0 — la sonde existe et expose sa méthode d'agrégation."""

    def test_probe_model_exists(self):
        probe = self.env['analytics.lab.probe']
        self.assertTrue(hasattr(probe, 'ca_par_commercial'))
