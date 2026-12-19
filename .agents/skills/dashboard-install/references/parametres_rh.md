# Paramètres RH

- Activer `dashboards.human_resources.parametres_rh` dans le [parcours commun](../SKILL.md).
- Interfaces `paie` · Marts `human_resources`.
- Sélection dbt `+tag:parametres_rh` · PBIT Core `reporting/human_resources/parametres_rh/parametres_rh.pbit`.

1. Vérifier l’accès aux référentiels Paie des lieux et corps d’emploi, aux affectations GRH et aux données d’emploi, d’absence et de paiement consultées par les modèles. Le graphe du tableau ne requiert aucune seed CSS ni adaptateur spécifique. Garder les parents nécessaires aux autres modèles activés dans le mart.
2. Construire les inventaires `prmrh_report_liste_corps_empl` et `prmrh_report_liste_lieu_trav`. Comparer les codes utilisés aux référentiels, vérifier les libellés absents et distinguer un code inutilisé d’un code consommé sans description.
3. Utiliser ces écarts pour préparer les mappings des autres tableaux RH. Confirmer les corrections auprès du CSS avant de modifier ses seeds.
