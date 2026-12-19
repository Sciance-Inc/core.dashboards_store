# Suivi de la diplomation

- Activer `dashboards.educ_serv.diplome` dans le [parcours commun](../SKILL.md).
- Interfaces `gpi`, `jade` · Marts `educ_serv`.
- Sélection dbt `+tag:diplome` · PBIT Core `reporting/educ_serv/diplome/diplome.pbit`.

1. Préparer les [populations FGJ](prerequis.md). Vérifier que les résultats de sanction Jade et les dossiers GPI couvrent la même cohorte et que les identifiants se rapprochent.
2. Utiliser la seed Core `seeds/dashboards/educ_serv/diplome/matiere_evalue.csv`. Elle associe `code_matiere` et `friendly_name`. Vérifier les codes des matières sanctionnées et leurs zéros initiaux. Aucun CSV CSS supplémentaire n’est requis par défaut.
3. Dans `dip_report_suivi_diplome`, vérifier les matières et unités d’un dossier connu, puis les effectifs par école. Distinguer une note manquante d’une matière absente de la liste.
