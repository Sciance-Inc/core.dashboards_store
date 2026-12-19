# Résultats scolaires

- Activer `dashboards.educ_serv.res_scolaires` dans le [parcours commun](../SKILL.md).
- Interfaces `gpi` · Marts `educ_serv`.
- Sélection dbt `+tag:res_scolaires` · PBIT Core `reporting/educ_serv/res_scolaires/res_scolaires.pbit`.

1. Préparer les [populations FGJ](prerequis.md). Vérifier les étapes, les matières et `vars.marts.educ_serv.recency.years_of_data_grades`. Contrôler `vars.res_scolaires.threshold` si le CSS l’a défini. La valeur de repli du modèle est 70.
2. Comparer les matières de GPI à la seed Core `default_matiere`. Pour les codes supplémentaires uniquement, créer `seeds/dashboards/educ_serv/res_scolaires/custom_matiere.csv` dans le CSS, en-tête `cod_matiere,des_matiere`. Charger `custom_matiere` dans `<préfixe>_res_scolaires_seeds` avant le build. `resco_dim_matiere` utilise une union qui conserve les doublons.
3. Contrôler les résultats au bilan et par étape, par matière et par compétence. Comparer les effectifs des rapports école et CSS. Tester des notes juste sous le seuil et au seuil, ainsi qu’une note absente.
