# Personnel actif

- Activer `dashboards.human_resources.emp_actif` dans le [parcours commun](../SKILL.md).
- Interfaces `paie` · Marts `human_resources`.
- Sélection dbt `+tag:emp_actif` · PBIT Core `reporting/human_resources/emp_actif/emp_actif.pbit`.

1. Créer [les états d’emploi et les statuts d’engagement](prerequis.md). Valider `etat_actif` et `is_reg` pour chaque année. Conserver la seed Core `int_sequence_0_to_1000`. Aucun adaptateur propre au rapport n’est requis.
2. Régler `vars.emp_actif.nbrs_sem_dern_paie` en semaines selon le cycle de paie du CSS. La valeur de repli est 1. Examiner les dossiers actifs et leur emploi principal dans `i_pai_dos` et `i_pai_dos_empl`.
3. Vérifier `emp_actif_fact_base` puis `ema_report_emp_actif` sur des dossiers de part et d’autre de la limite de récence. Réconcilier le nombre de matricules distincts avec les RH et examiner les emplois multiples. Valider les droits avant toute consultation nominative.
