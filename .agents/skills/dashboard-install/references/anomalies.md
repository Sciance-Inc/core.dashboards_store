# Anomalies d’organisation scolaire

- Activer `dashboards.org_scolaire.anomalies` dans le [parcours commun](../SKILL.md).
- Interfaces `gpi`, `jade` · Marts `educ_serv`.
- Sélection dbt `+tag:anomalies` · PBIT Core `reporting/org_scolaire/anomalies/anomalies.pbit`.

1. Vérifier les dossiers GPI et les sources Jade. Reprendre le SQL CSS rendu `models/dashboards/org_scolaire/anomalies/staging/anml_stg_population.sql`. Ce modèle local est requis. Son contrat est défini dans `models/dashboards/org_scolaire/anomalies/adapters.yml` de Core. Aucune seed spécifique n’est nécessaire.
2. Partir des dossiers annuels actifs `i_gpm_e_dan` et des écoles `i_gpm_t_eco`. Définir les années, écoles, ordres et classes à surveiller. Les filtres commentés du template sont des exemples. Vérifier les couples `id_eco, fiche` non nuls, les exclusions et la couverture. Éviter de filtrer les anomalies que le rapport doit détecter.
3. Contrôler séparément `anml_report_classe_ordre_enseignement`, `anml_report_eleves_doublons_actifs` et `anml_report_eleves_doublons_fin_fre`. Vérifier un cas connu et un dossier sain. Un rapport vide peut venir d’une population vide.
