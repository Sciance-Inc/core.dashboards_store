# Effectif du CSS

- Activer `dashboards.educ_serv.effectif_css` dans le [parcours commun](../SKILL.md).
- Interfaces `gpi` · Marts `educ_serv`.
- Sélection dbt `+tag:effectif_css` · PBIT Core `reporting/educ_serv/effectif_css/effectif_css.pbit`.

1. Préparer les [cinq populations FGJ](prerequis.md). Réconcilier les effectifs par ordre d’enseignement et école. Aucune seed propre au rapport n’est requise.
2. Le modèle Core `stg_check_passepartout` est vide par défaut. Pour distinguer Passe-Partout, reprendre les instructions du fichier CSS `models/dashboards/educ_serv/effectif_css/staging/stg_check_passepartout.md`. Créer le SQL du même nom qui renvoie les couples distincts `code_perm, id_eco` identifiés dans le préscolaire. Valider les codes de groupe locaux. Désactiver `dashboards.educ_serv.effectif_css.staging.stg_check_passepartout` dans le bloc Core et activer la surcharge CSS avec le schéma et le tag du tableau.
3. Dans `eff_report_effectif_css`, vérifier sur une école que la somme des groupes séparés redonne le total du préscolaire avant séparation. Contrôler les changements d’école en cours d’année.
