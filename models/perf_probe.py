from odoo import models
from odoo.tools import SQL


class AnalyticsLabPerf(models.AbstractModel):
    """Sonde de performance ORM vs SQL direct (ebook E5 Ch.9).

    AbstractModel : aucune table PostgreSQL, aucune ACL nécessaire.
    Les méthodes illustrent trois niveaux d'accès aux données :

    - top_clients_orm()         : agrégation via _read_group (ORM pur).
    - top_clients_raw()         : agrégation + fenêtrage via cr.execute.
    - explain_top_clients_raw() : plan EXPLAIN ANALYZE de la même requête.
    """

    _name = 'analytics.lab.perf'
    _description = "Sonde de performance ORM vs SQL direct (ebook E5 Ch.9)"

    def top_clients_orm(self, limit=5):
        """Top clients par CA confirmé — ORM pur.

        Retour : list[tuple] -> [(partner_recordset, float_sum), ...]
        Trié par amount_total:sum desc (même ordre que top_clients_raw).
        """
        return self.env['sale.order']._read_group(
            domain=[('state', '=', 'sale')],
            groupby=['partner_id'],
            aggregates=['amount_total:sum'],
            order='amount_total:sum desc',
            limit=limit,
        )

    def top_clients_raw(self, limit=5):
        """Top clients par CA confirmé — SQL direct avec RANK().

        RANK() OVER exprime en SQL ce que l'ORM ne sait pas générer : un rang
        de fenêtrage calculé en une seule passe, sans sous-requête imbriquée.
        Valeurs passées en paramètres de SQL() (jamais de f-string) pour prévenir
        les injections. Le SQL direct ignore les droits ir.access : le filtre
        company_id = ANY(env.companies) est écrit à la main.
        Retour : list[dict] -> [{'partner_id': int, 'total': float, 'rang': int}, ...]
        """
        self.env.cr.execute(SQL("""
            SELECT partner_id,
                   SUM(amount_total) AS total,
                   RANK() OVER (ORDER BY SUM(amount_total) DESC) AS rang
            FROM sale_order
            WHERE state = %s
              AND company_id = ANY(%s)
            GROUP BY partner_id
            ORDER BY total DESC
            LIMIT %s
        """, 'sale', self.env.companies.ids, limit))
        return self.env.cr.dictfetchall()

    def explain_top_clients_raw(self, limit=5):
        """Plan EXPLAIN ANALYZE de la requête top_clients_raw.

        Retourne le plan sous forme de chaîne multilignes, tel que PostgreSQL
        l'affiche : nœuds d'exécution (WindowAgg, Aggregate, Seq Scan…),
        coût estimé et temps réel mesurés sur les données courantes.
        """
        self.env.cr.execute(SQL("""
            EXPLAIN ANALYZE
            SELECT partner_id,
                   SUM(amount_total) AS total,
                   RANK() OVER (ORDER BY SUM(amount_total) DESC) AS rang
            FROM sale_order
            WHERE state = %s
              AND company_id = ANY(%s)
            GROUP BY partner_id
            ORDER BY total DESC
            LIMIT %s
        """, 'sale', self.env.companies.ids, limit))
        return "\n".join(row[0] for row in self.env.cr.fetchall())
