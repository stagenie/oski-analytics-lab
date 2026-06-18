{
    'name': 'OSki Analytics Lab',
    'version': '19.0.1.10.0',
    'category': 'Productivity/Reporting',
    'summary': "Module compagnon de l'ebook E5 — états & analyse Odoo 19",
    'description': """
Module fil rouge de l'ebook OdooSkills E5 « Construire ses états d'analyse Odoo 19 ».
Construit incrémentalement chapitre par chapitre : agrégation ORM (_read_group),
vues analyse, modèles SQL _auto=False, SQL direct, sécurité multi-société,
report QWeb, jusqu'au tableau de bord (capstone).
    """,
    'author': 'OdooSkills',
    'website': 'https://odooskills.com',
    'license': 'LGPL-3',
    'depends': ['sale'],
    'data': [
        'security/ir.model.access.csv',
        'security/report_rules.xml',
        'views/sale_margin_views.xml',
        'report/sale_margin_report_qweb.xml',
        'data/cron_refresh.xml',
    ],
    'installable': True,
    'application': False,
}
