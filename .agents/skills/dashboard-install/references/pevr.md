# Plan d’engagement vers la réussite

- Activer `dashboards.direction_generale.pevr` dans le [parcours commun](../SKILL.md).
- Interfaces `gpi` · Marts `educ_serv`.
- Sélection dbt `+tag:pevr` · PBIT Core `reporting/direction_generale/pevr/pevr.pbit`.

1. Préparer les [populations FGJ](prerequis.md). Partir des trois seeds Core `indicateurs_pevr_meq`, `indicateurs_pevr_charl` et `cibles_indicateurs_annuelles_pevr`. Vérifier quelle part du PEVR est couverte par les données locales.
2. Pour une personnalisation, créer les trois fichiers ci-dessous dans `seeds/dashboards/direction_generale/pevr/` du CSS. Copier les en-têtes du contrat Core correspondant, puis renseigner les identifiants et les années du plan approuvé. Les fichiers d’exemple du template sous `seeds/marts/direction_generale/pevr/` portent d’autres noms. Vérifier les noms physiques attendus par les dimensions avant de les utiliser.

| Fichier CSS | Contenu à préparer |
| --- | --- |
| `custom_indicateurs_pevr_meq.csv` | Objectif, identifiants MEQ et CSS, description, matière et compétence. Vérifier la priorité par identifiant MEQ dans `pevr_dim_indicateurs`. |
| `custom_indicateurs_pevr_charl.csv` | Identifiants, année scolaire, taux et cible issus des résultats Charlemagne. |
| `custom_cibles_indicateurs_annuelles_pevr.csv` | Identifiants, année scolaire et cible approuvée. |

3. Charger les trois seeds personnalisées avant le build dans `<préfixe>_dashboard_pevr_seeds`. Contrôler les logs de détection des relations et le résultat de `seeds_validator` qui attend trois tables personnalisées. Distinguer une configuration par défaut d’une personnalisation incomplète.
4. Vérifier un indicateur sur plusieurs années, la valeur de départ, le taux et la cible dans `pevr_indicateur_charl`. Contrôler l’absence de doublons et de cibles sans indicateur.
