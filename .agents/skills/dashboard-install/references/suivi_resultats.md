# Suivi des résultats

- Activer `dashboards.educ_serv.suivi_resultats` dans le [parcours commun](../SKILL.md).
- Interfaces `gpi` · Marts `educ_serv`.
- Sélection dbt `+tag:suivi_resultats` · PBIT Core `reporting/educ_serv/suivi_resultats/suivi_resultats.pbit`.

1. Activer aussi `dashboards.educ_serv.res_scolaires` et préparer [Résultats scolaires](res_scolaires.md), dont les populations FGJ et la liste des matières. Le rapport amont n’a pas à être publié.
2. Comparer les cours à suivre à la seed Core `default_tracked_courses`. Pour compléter la liste, créer `seeds/dashboards/educ_serv/suivi_resultats/custom_tracked_courses.csv` dans le CSS, en-tête `code_matiere,description_matiere`. Éviter les codes déjà fournis par Core. Charger explicitement dans `<préfixe>_dashboard_suivi_resultats` avant la construction de `srslt_stg_matieres_suivi`.
3. Vérifier le premier mot des descriptions qui sert à extraire la discipline et le test `accepted_values`. Comparer `srslt_report_portrait_eleve` aux résultats d’un dossier connu et aux matières suivies. Valider les droits sur les données nominatives.
