# Absentéisme chronique

- Activer `dashboards.educ_serv.chronic_absenteeism` dans le [parcours commun](../SKILL.md).
- Interfaces `gpi` · Marts `educ_serv`.
- Sélection dbt `+tag:chronic_absenteeism` · PBIT Core `reporting/educ_serv/chronic_absenteeism/chronic_absenteism.pbit`.

1. Préparer les [populations FGJ](prerequis.md) et vérifier le périmètre des motifs dans la [fiche Absences](absenteeism.md). L’activation de l’autre tableau n’est pas requise.
2. Charger les seeds Core `int_sequence_0_to_1000` et `repartition_brackets`. Lire les classes de `seeds/dashboards/educ_serv/chronic_absenteeism/repartition_brackets.csv`. Pour les personnaliser, créer une seed CSS de même contrat `lower_bound,upper_bound,name`, désactiver son homonyme Core et conserver son tag et ses types. Couvrir les durées attendues sans trou ni chevauchement, début inclus et fin exclue.
3. Contrôler une séquence à la frontière de deux classes dans `cabstsm_report_absences_concentration`. Comparer la liste des élèves et les agrégats sur une même école, année, population et catégorie. Tester l’accès restreint à la liste nominative.
