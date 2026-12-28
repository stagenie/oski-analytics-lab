# oski_analytics_lab

Module compagnon du livre OdooSkills **« Construire ses états d'analyse Odoo 20 »** (compatible Odoo 19) :
agrégation avec `_read_group`, vues d'analyse, modèles SQL `_auto = False`, performance, sécurité multi-société,
rapport QWeb et tableau de bord.

## Branches

| Branche | Odoo | Sécurité |
|---|---|---|
| `20.0` | 20.0 | `security/ir.access.csv` |
| `main` | 19.0 | `security/ir.model.access.csv` + `security/report_rules.xml` |

## Installation

```bash
# dans un dossier de l'addons_path (branche main pour Odoo 19)
git clone --branch 20.0 https://github.com/stagenie/oski-analytics-lab.git oski_analytics_lab
odoo-bin -c <conf> -d <base> -i oski_analytics_lab --with-demo --stop-after-init
```

L'annexe A du livre donne la table chapitre ↔ fichiers.

- **Licence** : LGPL-3 (voir `LICENSE`)
- **Éditeur** : OdooSkills — https://odooskills.com
