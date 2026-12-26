from odoo import api, models


class AnalyticsLabProbe(models.AbstractModel):
    """Sonde d'agrégation du module compagnon E5.

    Présente dès la genèse (Ch.0) pour le smoke test ; les méthodes
    d'agrégation réelles (_read_group) sont remplies au Ch.2.
    """

    _name = 'analytics.lab.probe'
    _description = "Sonde d'agrégation (ebook E5)"

    @api.model
    def ca_par_commercial(self):
        """CA confirmé par commercial — agrégation ORM pure (sans SQL).

        domain     : seules les commandes confirmées (state == 'sale').
        groupby    : dimension = le commercial (user_id, recordset res.users).
        aggregates : mesure = somme de amount_total.
        Retour : list[tuple] -> [(user_recordset, float_ca), ...].
        """
        return self.env['sale.order']._read_group(
            domain=[('state', '=', 'sale')],
            groupby=['user_id'],
            aggregates=['amount_total:sum'],
        )

    @api.model
    def ca_par_trimestre(self):
        """CA confirmé par trimestre — granularité date sur date_order.

        groupby    : 'date_order:quarter' regroupe par tranche de 3 mois.
        aggregates : somme de amount_total par trimestre.
        Retour : list[tuple] -> [(date_debut_trimestre, float_ca), ...] (datetime du 1er jour du trimestre).
        """
        return self.env['sale.order']._read_group(
            domain=[('state', '=', 'sale')],
            groupby=['date_order:quarter'],
            aggregates=['amount_total:sum'],
        )

    @api.model
    def gros_commerciaux(self, seuil=5000.0):
        """Commerciaux dont la somme de CA confirmé dépasse `seuil`.

        having : filtre portant sur l'agrégat (après regroupement),
                 contrairement à domain qui filtre les lignes (avant).
        aggregates : somme ET moyenne de amount_total par commercial.
        Retour : list[tuple] -> [(user_recordset, float_sum, float_avg), ...].
        """
        return self.env['sale.order']._read_group(
            domain=[('state', '=', 'sale')],
            groupby=['user_id'],
            aggregates=['amount_total:sum', 'amount_total:avg'],
            having=[('amount_total:sum', '>', seuil)],
        )
