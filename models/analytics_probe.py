from odoo import models


class AnalyticsLabProbe(models.AbstractModel):
    """Sonde d'agrégation du module compagnon E5.

    Présente dès la genèse (Ch.0) pour le smoke test ; les méthodes
    d'agrégation réelles (_read_group) sont remplies au Ch.2.
    """

    _name = 'analytics.lab.probe'
    _description = "Sonde d'agrégation (ebook E5)"

    def ca_par_commercial(self):
        # Implémentation réelle posée au Ch.2 ; squelette présent dès la
        # genèse pour valider que le modèle s'installe et expose la méthode.
        return self.env['sale.order']._read_group([], [], [])
