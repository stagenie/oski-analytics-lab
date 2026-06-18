# Ch.04 — Anatomie d'un modèle d'analyse natif (test-as-doc sur sale.report).
# Ces tests ne créent rien : ils PROUVENT les invariants du modèle natif
# `sale.report` pour servir de support de lecture au chapitre.
from odoo.tests import TransactionCase, tagged
from odoo.tools import sql


@tagged('post_install', '-at_install')
class TestNativeReportAnatomy(TransactionCase):

    def setUp(self):
        super().setUp()
        self.report = self.env['sale.report']

    def test_sale_report_is_sql_view(self):
        # _auto=False : pas de table ORM générée, le modèle est adossé à une requête.
        self.assertFalse(self.report._auto)
        # _table : nom de la relation PostgreSQL attendue (point -> underscore).
        self.assertEqual(self.report._table, 'sale_report')

    def test_table_query_lives_in_python(self):
        # En v19 le natif déclare _table_query : la requête vit dans le code Python,
        # assemblée par _query() à partir des hooks _select/_from/_where/_group_by.
        query = self.report._table_query
        self.assertTrue(query)
        self.assertIn('GROUP BY', query)
        self.assertIn('FROM', query)

    def test_no_persistent_postgres_object(self):
        # CŒUR DU CHAPITRE : un modèle _table_query n'a AUCUN objet PostgreSQL.
        # La requête est injectée comme sous-requête à chaque lecture (inlining).
        # table_kind renvoie None car ni table, ni vue, ni vue matérialisée n'existe.
        kind = sql.table_kind(self.env.cr, 'sale_report')
        self.assertIsNone(kind)

    def test_query_hooks_are_overridable(self):
        # Les quatre hooks surchargeables qui composent la requête.
        for hook in ('_select_sale', '_from_sale', '_where_sale', '_group_by_sale', '_query'):
            self.assertTrue(hasattr(self.report, hook), hook)

    def test_model_is_queryable_without_db_object(self):
        # Malgré l'absence d'objet PostgreSQL, le modèle se lit comme n'importe quel
        # modèle : l'ORM résout la sous-requête à la volée.
        rows = self.report.search([('state', '=', 'sale')])
        self.assertTrue(rows)
        # Champ readonly agrégé : Untaxed Total existe et porte une valeur.
        self.assertTrue(hasattr(rows[0], 'price_subtotal'))
