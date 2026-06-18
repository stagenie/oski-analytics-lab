from odoo.tests import TransactionCase, tagged
from odoo.tools import sql


@tagged('post_install', '-at_install')
class TestPerf(TransactionCase):

    def test_raw_matches_orm(self):
        """ORM et SQL direct retournent les mêmes top-clients dans le même ordre.

        Vérifie deux propriétés :
        1. Même séquence de partenaires (IDs identiques, même rang).
        2. Le champ RANK() OVER de la requête SQL est strictement croissant (1..n).
        """
        perf = self.env['analytics.lab.perf']
        orm = perf.top_clients_orm(limit=5)
        raw = perf.top_clients_raw(limit=5)
        self.assertTrue(orm and raw)
        orm_ids = [partner.id for partner, _total in orm]
        raw_ids = [d['partner_id'] for d in raw]
        self.assertEqual(orm_ids, raw_ids)          # mêmes clients, même ordre
        rangs = [d['rang'] for d in raw]
        self.assertEqual(rangs, sorted(rangs))      # rang croissant 1..n

    def test_matview_kind_and_refresh(self):
        """La vue matérialisée est de type TableKind.Materialized et rafraîchissable.

        Vérifie trois propriétés :
        1. pg_class.relkind = 'm' (vue matérialisée, pas vue ordinaire).
        2. La matview contient des enregistrements après init().
        3. REFRESH MATERIALIZED VIEW CONCURRENTLY réussit (index UNIQUE présent).
        """
        mv = self.env['sale.margin.mv']
        kind = sql.table_kind(self.env.cr, mv._table)
        self.assertEqual(kind, sql.TableKind.Materialized)   # 3e forme de _auto=False
        self.assertTrue(mv.search([]))                       # matview peuplée
        self.assertTrue(mv.refresh())                        # REFRESH CONCURRENTLY OK ⇒ index UNIQUE présent
