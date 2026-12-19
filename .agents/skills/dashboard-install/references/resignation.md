# Démissions

- Activer `dashboards.human_resources.resignation` dans le [parcours commun](../SKILL.md).
- Interfaces `paie` · Marts `human_resources`.
- Sélection dbt `+tag:resignation` · PBIT Core `reporting/human_resources/resignation/resignation.pbit`.

1. Créer [les états d’emploi et les statuts d’engagement](prerequis.md) et conserver la seed Core `int_sequence_0_to_1000`. Compléter explicitement `empl_resi` dans `etat_empl.csv`. Le modèle de départ du template ne le déduit pas. Classer les démissions validées à 1 et les autres états à 0.
2. Comparer les codes à ceux des retraites, fins de contrat et changements de poste. Contrôler la validité par année et la classification des engagements réguliers. Aucun adaptateur additionnel n’est requis.
3. Vérifier `fact_resignation` sur un dossier ayant plusieurs emplois et un retour en fonction. Réconcilier les départs et le dénominateur de `resignation_report_rate` par année avec les RH. Distinguer démissions et personnes distinctes.
