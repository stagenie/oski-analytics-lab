from odoo import fields, models, tools
from odoo.tools import SQL


class SaleFlowReport(models.Model):
    """État SQL composite — devis et commandes réunis en un seul flux.

    Modèle `_auto=False` (comme sale.margin.report, Ch.05) mais sa vue assemble
    DEUX sources hétérogènes par `UNION ALL` : les devis (state draft/sent) et
    les commandes confirmées (state sale). Une colonne `flow_type` discrimine
    l'origine de chaque ligne.

    Particularité d'un composite : aucun id natif ne peut servir de clé primaire.
    Ici les deux branches sont disjointes par l'état, mais dès que les sources se
    recouvrent ou proviennent de tables différentes (ventes + avoirs…), les id
    entrent en collision. `ROW_NUMBER() OVER (...)` fabrique un id unique et
    stable, indépendant des sources — le réflexe robuste pour tout modèle UNION.
    """
    _name = 'sale.flow.report'
    _description = "Flux devis / commandes (état composite)"
    _auto = False
    _order = 'date_order desc'

    flow_type = fields.Selection(
        [('quotation', "Devis"), ('order', "Commande")],
        string="Flux", readonly=True,
    )
    order_id = fields.Many2one('sale.order', string="Document", readonly=True)
    partner_id = fields.Many2one('res.partner', string="Client", readonly=True)
    user_id = fields.Many2one('res.users', string="Commercial", readonly=True)
    date_order = fields.Datetime(string="Date", readonly=True)
    amount_total = fields.Float(string="Total TTC", readonly=True)
    currency_id = fields.Many2one('res.currency', string="Devise", readonly=True)

    def init(self):
        # Recréée à chaque -u : la vue suit le code.
        tools.drop_view_if_exists(self.env.cr, self._table)
        # UNION ALL (pas UNION) : on NE dédoublonne PAS — chaque commande est une
        # ligne distincte de l'état, même si deux lignes étaient identiques.
        # ROW_NUMBER() OVER (...) fabrique l'id : les deux SELECT renvoient des
        # sale_order.id qui ne sont pas garantis uniques sur l'ensemble réuni ;
        # la clé primaire de la vue doit l'être. L'ORDER BY rend l'id stable
        # tant que les données ne changent pas (rejoué à l'identique au -u).
        # Colonnes alignées en type ET en ordre entre les deux branches : c'est
        # la contrainte du UNION (sinon erreur PostgreSQL).
        self.env.cr.execute(SQL("""
            CREATE OR REPLACE VIEW %s AS (
                SELECT
                    ROW_NUMBER() OVER (ORDER BY flow_type, order_id) AS id,
                    flux.*
                FROM (
                    SELECT
                        'quotation'::varchar AS flow_type,
                        s.id          AS order_id,
                        s.partner_id  AS partner_id,
                        s.user_id     AS user_id,
                        s.date_order  AS date_order,
                        s.amount_total AS amount_total,
                        s.currency_id AS currency_id
                    FROM sale_order s
                    WHERE s.state IN ('draft', 'sent')

                    UNION ALL

                    SELECT
                        'order'::varchar AS flow_type,
                        s.id          AS order_id,
                        s.partner_id  AS partner_id,
                        s.user_id     AS user_id,
                        s.date_order  AS date_order,
                        s.amount_total AS amount_total,
                        s.currency_id AS currency_id
                    FROM sale_order s
                    WHERE s.state = 'sale'
                ) flux
            )
        """, SQL.identifier(self._table)))
