from odoo import fields, models, tools


class SaleMarginReport(models.Model):
    """État SQL — marge par ligne de vente.

    Premier modèle maison `_auto=False` de l'ebook. Contrairement au natif
    `sale.report` (propriété `_table_query`, aucun objet PostgreSQL, Ch.04),
    ce modèle surcharge `init()` pour créer une VRAIE vue persistante, donc
    inspectable en `psql`. La marge = total HT − coût, calculée ligne à ligne :
    l'ORM ne sait pas exprimer cette soustraction inter-colonnes, d'où le SQL.
    """
    _name = 'sale.margin.report'
    _description = "Marge par ligne de vente"
    _auto = False
    _order = 'margin desc'

    order_id = fields.Many2one('sale.order', string="Commande", readonly=True)
    product_id = fields.Many2one('product.product', string="Article", readonly=True)
    price_subtotal = fields.Float(string="Total HT", readonly=True)
    cost_total = fields.Float(string="Coût total", readonly=True)
    margin = fields.Float(string="Marge", readonly=True)
    # Ch.6 — dimensions dénormalisées : des axes d'analyse ramenés par jointure.
    partner_id = fields.Many2one('res.partner', string="Client", readonly=True)
    user_id = fields.Many2one('res.users', string="Commercial", readonly=True)
    categ_id = fields.Many2one('product.category', string="Catégorie", readonly=True)
    currency_id = fields.Many2one('res.currency', string="Devise", readonly=True)

    def init(self):
        # Recréée à chaque mise à jour du module (-u) : la vue suit le code.
        tools.drop_view_if_exists(self.env.cr, self._table)
        # id = l.id : une colonne identifiant UNIQUE et STABLE est obligatoire,
        # l'ORM s'en sert comme clé primaire de chaque enregistrement lu.
        # Coût unitaire : standard_price est, en v19, un champ dépendant de la
        # société stocké en jsonb ({"<company_id>": valeur}) sur product_product
        # — extrait ici via l'opérateur ->> en clé de la société de la commande.
        # Jointures :
        #  - JOIN (INNER) sur sale_order et product_product : toujours présents,
        #    leur absence exclurait une ligne sans objet (filtrée plus bas).
        #  - LEFT JOIN sur product_template : ramène la catégorie comme LIBELLÉ ;
        #    LEFT préserve la ligne même si l'étiquette manque (catégorie nulle),
        #    là où un INNER la ferait disparaître silencieusement de l'état.
        self.env.cr.execute(f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                SELECT
                    l.id             AS id,
                    l.order_id       AS order_id,
                    l.product_id     AS product_id,
                    s.partner_id     AS partner_id,
                    s.user_id        AS user_id,
                    t.categ_id       AS categ_id,
                    s.currency_id    AS currency_id,
                    l.price_subtotal AS price_subtotal,
                    l.product_uom_qty
                        * COALESCE((pp.standard_price ->> s.company_id::text)::numeric, 0.0)
                        AS cost_total,
                    l.price_subtotal
                        - l.product_uom_qty
                          * COALESCE((pp.standard_price ->> s.company_id::text)::numeric, 0.0)
                        AS margin
                FROM sale_order_line l
                JOIN sale_order s ON s.id = l.order_id
                JOIN product_product pp ON pp.id = l.product_id
                LEFT JOIN product_template t ON t.id = pp.product_tmpl_id
                WHERE l.display_type IS NULL
                  AND l.product_id IS NOT NULL
            )
        """)
