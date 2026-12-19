# Personnel en congé

- Activer `dashboards.human_resources.emp_conge` dans le [parcours commun](../SKILL.md).
- Interfaces `paie` · Marts `human_resources`.
- Sélection dbt `+tag:emp_conge` · PBIT Core `reporting/human_resources/emp_conge/emp_conge.pbit`.

1. Créer [les états d’emploi](prerequis.md) depuis Paie. Valider les codes `empl_cong = 1` et l’indicateur de longue durée `cong_lt`. Conserver la seed Core `int_sequence_0_to_1000`. Aucune seed propre au tableau n’est requise.
2. Vérifier que les périodes d’emploi de `i_pai_hemp` rencontrent la ligne attendue dans `dim_employment_status_yearly`. Comparer les états avant et après un changement d’année scolaire.
3. Rapprocher `empcong_report_emp_conge` avec les dossiers Paie sur un congé actif, un congé terminé et un employé à plusieurs postes. Contrôler les dates et le lieu retenu avant d’interpréter les totaux.
