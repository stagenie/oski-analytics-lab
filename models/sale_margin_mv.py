from odoo import fields, models, tools
from odoo.tools import SQL


class SaleMarginMv(models.Model):
    """Top clients par marge — vue matérialisée PostgreSQL (ebook E5 Ch.9).

    Troisième forme de _auto=False après la vue ordinaire (sale.margin.report,
    Ch.5/6/8) et la vue non créée (_table_sql en 20 / _table_query en 19, sale.report, Ch.4) :
    une MATERIALIZED VIEW pré-agrège les données à la création et les met
    en cache sur disque. Avantage : lecture instantanée sans recalcul.
    Inconvénient : données potentiellement périmées entre deux REFRESH.

    init() est appelé par Odoo à chaque -u du module :
    tools.drop_view_if_exists() sait émettre DROP MATERIALIZED VIEW quand
    pg_class.relkind = 'm', garantissant l'idempotence.
    """

    _name = 'sale.margin.mv'
    _description = "Top clients par marge (vue matérialisée, ebook E5 Ch.9)"
    _auto = False
    _order = 'marge_total desc'

    partner_id = fields.Many2one('res.partner', string="Client", readonly=True)
    ca_total = fields.Float(string="CA total", readonly=True)
    marge_total = fields.Float(string="Marge totale", readonly=True)
    nb_lignes = fields.Integer(string="Lignes", readonly=True)

    def init(self):
        # Suppression propre : gère vue ordinaire ET vue matérialisée.
        tools.drop_view_if_exists(self.env.cr, self._table)
        # ROW_NUMBER() OVER fournit un id entier unique et stable sur la
        # durée de vie de la matview — obligatoire comme clé primaire ORM.
        # La matview agrège sale_margin_report (Ch.5/6/8) : on capitalise
        # sur le travail déjà fait (jointures, calcul de marge) sans le
        # dupliquer ici.
        self.env.cr.execute(SQL("""
            CREATE MATERIALIZED VIEW %s AS (
                SELECT ROW_NUMBER() OVER (ORDER BY SUM(margin) DESC) AS id,
                       partner_id,
                       SUM(price_subtotal) AS ca_total,
                       SUM(margin)         AS marge_total,
                       COUNT(*)            AS nb_lignes
                FROM sale_margin_report
                GROUP BY partner_id
            )
        """, SQL.identifier(self._table)))
        # Index UNIQUE sur id : requis par REFRESH CONCURRENTLY (PostgreSQL
        # l'exige pour pouvoir construire la nouvelle version sans verrou
        # exclusif, en lisant l'ancienne en parallèle).
        self.env.cr.execute(SQL(
            "CREATE UNIQUE INDEX %s ON %s (id)",
            SQL.identifier(f"{self._table}_id_uniq"), SQL.identifier(self._table),
        ))

    def refresh(self):
        """Rafraîchit la vue matérialisée sans verrou exclusif.

        CONCURRENTLY : la matview reste lisible pendant le rafraîchissement
        (nécessite l'index UNIQUE créé dans init()).
        Appelé par le cron quotidien.
        """
        self.env.cr.execute(
            SQL("REFRESH MATERIALIZED VIEW CONCURRENTLY %s", SQL.identifier(self._table))
        )
        return True
