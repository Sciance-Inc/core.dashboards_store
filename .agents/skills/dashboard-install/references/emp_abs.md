# Absences du personnel

- Activer `dashboards.human_resources.emp_abs` dans le [parcours commun](../SKILL.md).
- Interfaces `paie` · Marts `human_resources`.
- Sélection dbt `+tag:emp_abs` · PBIT Core `reporting/human_resources/emp_abs/emp_abs.pbit`.

1. Préparer les [états d’emploi](prerequis.md). Vérifier `type_duration` avec les RH, 1 pour la longue durée. Comparer les codes des absences Paie avec les lignes de `i_pai_hemp` qui couvrent leur date.
2. Compléter les trois CSV ci-dessous dans `seeds/marts/human_resources/`. Partir des codes distincts observés dans `i_pai_habs` et du référentiel des corps d’emploi. Les en-têtes sont disponibles dans le template.

| Seed | Préparation |
| --- | --- |
| `type_absence.csv` | `motif_id,categorie,statut`. Une ligne par motif. **0 inclut le motif**, 1 le désactive. Un motif absent disparaît à la jointure interne. |
| `code_paiement.csv` | `code_pmnt,statut`. Une ligne par code. Ici **1 indique la longue durée**. Comparer aux états d’emploi. |
| `heure_quotidienne.csv` | `categorie_emp,poste_specifique,corp_empl,heure`. Valider les heures journalières et exceptions RH. Tester les corps partageant un premier chiffre, car `fact_absence` joint sur cette catégorie. |

3. Créer `seeds/dashboards/human_resources/emp_abs/secteur.csv` dans le CSS avec `lieu_trav,secteur_Id,secteur_Descr,ordre_Ens`. Extraire les lieux Paie, ajouter secteur et ordre validés. Contrôler les codes non numériques avant la conversion en entier du rapport.
4. Charger les cinq seeds et vérifier `stg_absences_scolaires_unpivot`, `fact_absence` et `emp_abs_report_absence`. Comparer les jours, les heures et les équivalents temps complet avec Paie pour une absence partielle et une absence longue. Expliquer les lignes perdues par motif, calendrier ou statut.
