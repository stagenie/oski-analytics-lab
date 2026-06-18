from odoo import api, models


class ReportTop10Marge(models.AbstractModel):
    """Alimentation du PDF top-10 clients par marge.

    Report global : docids est vide (aucun enregistrement sélectionné).
    Les données viennent de _get_report_values, pas de docids.
    Convention de nommage stricte : 'report.' + report_name de l'action.
    """
    _name = 'report.oski_analytics_lab.top10_marge'
    _description = "Données du PDF top-10 clients par marge"

    @api.model
    def _get_report_values(self, docids, data=None):
        # docids est ignoré : report global, aucun enregistrement sélectionné.
        # Les 10 lignes triées margin desc alimentent le template via 'lignes'.
        lignes = self.env['sale.margin.report'].search(
            [], order='margin desc', limit=10,
        )
        return {
            'doc_ids': docids,
            'doc_model': 'sale.margin.report',
            'lignes': lignes,
        }
