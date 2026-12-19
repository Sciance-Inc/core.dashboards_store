# Vue prédictive agrégée

- Activer `dashboards.educ_serv.predictive_view_aggregated` dans le [parcours commun](../SKILL.md).
- Interfaces `gpi`, `prodrome` · Marts `educ_serv`.
- Sélection dbt `+tag:predictive_view_aggregated` · PBIT Core `reporting/educ_serv/predictive_view_aggregated/predictive_view_aggregated.pbit`.

1. Préparer les [populations FGJ](prerequis.md). Vérifier l’accès de lecture aux sorties de probabilités et de contributions SHAP dans `database_prodrome`, ainsi que la correspondance des fiches GPI.
2. Dans `seeds/dashboards/predictive_view_aggregated/predictive_models_to_include.csv` du CSS, partir des couples `model,target` disponibles et ne garder que ceux validés pour la diffusion. Dédupliquer les paires et retirer les exemples étrangers au CSS. Vérifier dans le manifeste le schéma `dashboard_predictive_view_aggregated`. Le graphe utilise aussi `int_sequence_0_to_1000` de Core.
3. Vérifier les couples effectivement renvoyés par `i_core_models_reporting_probabilities` et `i_core_models_reporting_shap`. Rapprocher les fiches avec `spine` pour la période choisie. Contrôler les dénominateurs de `prdctv_vw_report_aggregated_metrics`, les scores SHAP par école et les accès. Ne pas exporter de scores individuels pour la recette.
