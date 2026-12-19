# Retraites

- Activer `dashboards.human_resources.retirement` dans le [parcours commun](../SKILL.md).
- Interfaces `paie` · Marts `human_resources`.
- Sélection dbt `+tag:retirement` · PBIT Core `reporting/human_resources/retirement/retirement.pbit`.

1. Créer [les états d’emploi et les statuts d’engagement](prerequis.md). Valider `empl_retr = 1` pour les états de retraite, `etat_actif` pour la population exposée et `is_reg` pour les engagements. Conserver la seed Core `int_sequence_0_to_1000`.
2. Contrôler les dates d’effet et les années de validité dans `stg_activity_history` et `dim_employment_status_yearly`. Dans `fact_retirement`, le classement par date décroissante retient la date la plus récente pour un matricule. Valider les cas de retour en emploi avec les RH.
3. Rapprocher les départs observés des données Paie. Contrôler les âges atypiques et les cohortes de `rtmrt_report_survival_curve`. Distinguer les départs observés des prévisions de `rtmrt_report_retiring_forecasts`.
