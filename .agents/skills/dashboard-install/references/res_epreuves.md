# Résultats aux épreuves

- Activer `dashboards.educ_serv.res_epreuves` dans le [parcours commun](../SKILL.md).
- Interfaces `gpi`, `jade` · Marts `educ_serv`.
- Sélection dbt `+tag:res_epreuves` · PBIT Core `reporting/educ_serv/res_epreuves/rslt_epreuves.pbit`.

1. Préparer les [populations FGJ](prerequis.md) et définir `vars.dashboards.res_epreuves.cod_css` comme motif SQL LIKE entre guillemets. Le déterminer à partir des codes officiels GPI et des résultats Jade. Vérifier les écoles incluses et exclues. Remplacer la valeur fictive du template. Ce paramètre sert également au mart de défavorisation.
2. Utiliser les seeds Core `rstep_epreuves_communes` et `rstep_liste_matiere_epr_unique`. Vérifier les codes matière et compétence. Les deux fichiers optionnels ci-dessous se placent dans `seeds/dashboards/educ_serv/res_epreuves/` du CSS. Les charger explicitement dans `<préfixe>_res_epreuves_seeds` avant le build.
3. Pour les épreuves locales, créer `rstep_epreuves_personnalisees.csv` avec les champs lus par `rstep_dim_epreuves`, soit `code_matiere,no_competence,code_etape,friendly_name`. Partir des épreuves réellement administrées par le CSS. Vérifier le code d’étape et les doublons avec les épreuves communes, qui utilisent `EX`. L’union conserve les doublons.
4. Pour les comparaisons ministérielles, consolider les exports Charlemagne selon `analyses/dashboards/res_epreuves/fichier_traitement.xlsm`. Produire `fichier_consolide_epreuves_ministerielles.csv` avec les colonnes du `schema.yml` Core, de `annee` à `pct_reust_rf`. Sans fichier, `rstep_stg_fichier_consolide_epreuves_ministerielles` renvoie une table vide. Signaler cette limite.
5. Contrôler `rstep_fact_epreuves_uniques` par année, session et matière, notamment les reprises de janvier. Vérifier les rapports internes et ministériels séparément. Pour Efficacité seule, vérifier les parents du fait requis avant de préparer les options propres à la publication du rapport Épreuves.
