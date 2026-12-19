# Absences et retards des élèves

- Activer `dashboards.educ_serv.absenteeism` dans le [parcours commun](../SKILL.md).
- Interfaces `gpi` · Marts `educ_serv`.
- Sélection dbt `+tag:absenteeism` · PBIT Core `reporting/educ_serv/absenteeism/abseenteism.pbit`.

1. Vérifier `vars.marts.educ_serv.recency.years_of_data_absences` et les périodes du calendrier GPI. Le graphe du rapport n’exige aucune seed CSS spécifique ni les cinq populations FGJ pour calculer les absences quotidiennes.
2. Examiner les motifs GPI par école et année dans `i_gpm_t_motif_abs`. Pour changer le périmètre, surcharger dans le CSS `models/marts/educ_serv/staging/absences/stg_dim_absences_retards_inclusion.sql` avec le même contrat. Conserver une ligne par `id_eco, motif_abs`. Vérifier le sens de `cpt_abs` avant d’exclure des motifs. Cette règle est partagée avec l’absentéisme chronique.
3. Après construction, confronter une journée à GPI, notamment les périodes attendues. Dans `fact_absences_retards_daily`, isoler le total `is_aggregate_kind = 1` des lignes par type. Vérifier les filtres école et année de `abstsm_report_filters`, puis les taux journaliers et par étape.
