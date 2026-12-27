{
    'name': 'OSki Analytics Lab',
    'version': '20.0.1.0.0',
    'category': 'Productivity/Reporting',
    'summary': "Module compagnon du livre « Construire ses états d'analyse Odoo 20 » (compatible Odoo 19)",
    'description': """
Module fil rouge du livre OdooSkills « Construire ses états d'analyse Odoo » (édition Odoo 20, compatible 19).
Construit incrémentalement chapitre par chapitre : agrégation ORM (_read_group),
vues analyse, modèles SQL _auto=False, SQL direct, sécurité multi-société,
report QWeb, jusqu'au tableau de bord (capstone).
    """,
    'author': 'OdooSkills',
    'website': 'https://odooskills.com',
    'license': 'LGPL-3',
    'depends': ['sale', 'board'],
    'data': [
        'views/sale_margin_views.xml',
        'views/analytics_dashboard.xml',
        'report/sale_margin_report_qweb.xml',
        'data/cron_refresh.xml',
        'security/ir.access.csv',
    ],
    'installable': True,
    'application': False,
}
