# Efficacité des ressources

- Activer `dashboards.human_resources.efficacite` dans le [parcours commun](../SKILL.md).
- Interfaces `paie`, `gpi`, `jade` · Marts `human_resources`, `educ_serv`.
- Sélection dbt `+tag:efficacite` · PBIT Core `reporting/human_resources/efficacite/efficacite.pbit`.

Distinguer une première installation Core et la migration d’un CSS ayant déjà ses propres calculs.

## Activer le graphe

Fusionner ces branches dans le projet CSS. Remplacer `mon_css` par son nom dbt. Les deux blocs de surcharge de `stg_eff_indices_besoin_extension` vont ensemble si le fichier CSS du template est présent. Sans ce fichier, conserver le staging Core actif et omettre la désactivation imbriquée.

```yaml
models:
  mon_css:
    dashboards:
      human_resources:
        efficacite:
          +enabled: true
          +tags: [human_resources, efficacite]
          +schema: dashboard_efficacite
  core_dashboards_store:
    interfaces:
      gpi: {+enabled: true}
      jade: {+enabled: true}
      paie: {+enabled: true}
    marts:
      educ_serv: {+enabled: true}
      human_resources: {+enabled: true}
    dashboards:
      educ_serv:
        res_epreuves: {+enabled: true}
      human_resources:
        efficacite:
          +enabled: true
          staging:
            stg_eff_indices_besoin_extension: {+enabled: false}
```

- Préparer les [populations FGJ et états d’emploi](prerequis.md). Vérifier les sources GPI, Jade et Paie. Pour les [épreuves](res_epreuves.md), régler `vars.dashboards.res_epreuves.cod_css` selon les codes officiels locaux et vérifier `rstep_fact_epreuves_uniques`. La dépendance technique n’implique aucune publication du rapport Épreuves.
- Dans un projet qui active chaque modèle séparément, vérifier notamment `fact_indices_defavorisation`, la seed Core `indices_defavorisation_meq`, `stg_eff_imse`, les parents des paiements et les modèles scolaires. Un ancien périmètre limité à l’ACP peut bloquer le nouvel indice.

## Construire les lieux jumelés

Créer les CSV sous `seeds/dashboards/human_resources/efficacite/` du CSS. Reprendre le contrat du `schema.yml` Core, schéma attendu `<préfixe>_dashboard_efficacite_seeds`. Remplacer les exemples du template par des codes locaux en texte. Pour un déploiement existant, comparer les extractions aux fichiers en place et traiter les nouveaux codes séparément.

1. Compiler `dbt compile --profiles-dir . --target dev --select get_eff_ecole_gpi_to_lieu_jumele get_eff_lieu_trav_to_lieu_jumele` depuis le CSS. Exécuter les deux SELECT compilés de `analyses/bootstrap/`. Si les analyses manquent, reprendre les versions rendues du template. Les interfaces éphémères ne sont pas forcément des tables SQL.
2. Pour `eff_ecole_gpi_to_lieu_jumele.csv`, partir des `eco` distincts de `i_gpm_t_eco` hors valeurs nulles et `000`. Produire `ecole_gpi,lieu_jumele`. Initialiser chaque lieu avec son code local puis rattacher les satellites au parent validé. Conserver un seul lieu par école.
3. Pour `eff_lieu_trav_to_lieu_jumele.csv`, partir des codes distincts non nuls de `i_pai_tab_lieu_trav`. Produire `lieu_trav,lieu_jumele`. Rapprocher séparément les lieux Paie du même référentiel. Ne pas déduire une équivalence de la seule ressemblance des codes. Identifier les lieux administratifs et les exclusions.
4. Charger ces deux seeds. Comme dans l’analyse `get_eff_reporting_configuration.sql` de CSSLR, extraire les `lieu_jumele` distincts du mapping GPI validé. Produire `eff_reporting_configuration.csv` avec `lieu_jumele,is_school_comparable,nom_lieu_jumele,categorie_lieu_jumele`. Valider le 0/1 de comparabilité. Laisser les libellés vides pour utiliser GPI ou préciser le nom et la catégorie du parent en cas de regroupement.
5. Vérifier les doublons par code source, les lieux sans configuration et les écoles sans correspondance. Plusieurs écoles ou plusieurs lieux de travail peuvent partager un lieu jumelé. Joindre directement les deux mappings sur ce lieu peut multiplier les montants.

**Exemple vérifié dans les mappings de CSSLR.** Les écoles GPI `009` et `032` et les lieux Paie `007` et `040` convergent vers `040`. En revanche, l’école GPI `007` rejoint `024`. Ce cas montre pourquoi il faut deux tables indépendantes. Pour valider le rapprochement, compter les élèves et les paiements séparément avant de comparer leurs agrégats par lieu et année. Une école peut être présente dans le mapping et exclue des populations, par exemple pour les cours d’été.

## Classer les emplois

Dans le parcours Core standard, créer `eff_categories_emploi_personnalises.csv` avec `corp_empl,description_corps_empl,categorie`. Partir des codes et descriptions de `i_pai_tab_corp_empl`, rapprocher la seed Core `eff_categories_emploi` et valider les exceptions avec les RH. Couvrir les corps utilisés, une ligne par code. Charger cette seed avant le build. Malgré le repli de `eff_dim_categorie` sur la seed Core, `eff_conf_effectif_type_poste` référence directement la version personnalisée dans cette révision.

**Variante CSSLR** — le CSS fournit les interfaces locales Paie `i_pai_tab_empl_corp_empl` et `i_pai_tab_categ_empl`. Sa surcharge `dimensions/eff_dim_categorie.sql` relie les corps aux catégories et retient le plus petit code en cas de choix multiple. Sa surcharge `pbi_tables/configuration/eff_conf_effectif_type_poste.sql` lit cette dimension. Pour reprendre cette stratégie, valider la règle de départage, fournir les deux interfaces et les deux surcharges, désactiver les deux modèles Core correspondants et vérifier les consommateurs avant d’omettre le CSV personnalisé. Contrôler également le stamper des sorties CSS.

## Calculer l’ACP et installer les autres indices

1. Après validation des lieux et des populations, construire `dbt build --profiles-dir . --target dev --select +eff_fact_eleve_fgj`. Depuis sa relation physique, exporter seulement les agrégats suivants, une observation par lieu et année. Remplacer le nom entre chevrons par la relation du manifeste.

```sql
select
    count(fiche) as n_eleves,
    1.0 * sum(is_difficulte) / nullif(count(fiche), 0) as p_difficulte,
    1.0 * sum(is_pi) / nullif(count(fiche), 0) as p_pi
from <relation_eff_fact_eleve_fgj>
group by lieu_jumele, annee
```

2. Contrôler les valeurs manquantes, la variance et la période. Dans une copie locale de `analyses/dashboards/efficacite/Dashboard_efficacite_extract_coeff.py` de Core, régler `DATA_PATH` sur cet export. Utiliser pandas et scikit-learn. Afficher `coefficients_pc1` explicitement en mode script. Vérifier le sens de l’axe avec des écoles connues. Reporter les trois poids dans cet ordre sur **une seule ligne** de `eff_coefficients_premier_axes.csv`, en-tête `w_totaux_eleve,w_nb_difficulte,w_pi`. Le modèle fait un produit cartésien avec cette seed. Zéro ligne supprime les scores et deux lignes les doublent.
3. **Variante CSSDL** — sa surcharge de `eff_fact_coef_difficulte` utilise `w_totaux_eleve,w_imse,w_grp_reduit` et une seed locale `eff_imse`. Ces poids ne sont pas interchangeables avec ceux de Core. Sa répartition comptable utilise `stg_paiement_history_payment_distribution` et l’interface locale `i_pai_hchq_pmnt_dist_cmpt`. Vérifier les clés du groupe de paiement et la conservation des montants avant de changer de méthode. Préserver les règles locales validées. Comparer les résultats avant et après migration sur les mêmes lieux et années.
4. Dans Core, `stg_eff_imse` retient le rang diffusé maximal par lieu et année. Vérifier la correspondance `eco_off` et année dans le mart, puis `eco` et `ecole_gpi` dans le mapping. Pour un indice local, adapter `stg_eff_indices_besoin_extension.sql` dans le CSS. Conserver l’IMSE une seule fois et ajouter les autres sélections par `union all`. Fournir `lieu_jumele, annee, type_indice, cohort_difficulty_score` sans valeur nulle. L’ACP est déjà fournie par Core. Lors de la migration d’un ancien staging `_custom`, vérifier les noms, les références, les tests et l’union active.

## Recette

- **CSSLR** — après `dbt parse --profiles-dir . --target dev --no-partial-parse`, lancer `python tests/check_efficacite.py target/manifest.json` depuis ce CSS si le contrôle est présent. Il vérifie notamment que les lieux GPI jumelés sont couverts par Paie et correspondent exactement aux lieux configurés. Il suppose aussi un projet dédié à Efficacité. Pour un CSS multi-tableaux, contrôler le sous-graphe sélectionné sans exclure ses autres rapports.
- **CSSDL** — vérifier la sélection du test local `tests/eff_resolution_indices_besoin.sql` et les tests Core de la version cible avant de reprendre une ancienne désactivation de test. Vérifier les calculs locaux dans le SQL et les en-têtes des seeds, même si le README décrit encore une ancienne méthode.

- Vérifier `dbt ls --profiles-dir . --target dev --select +tag:efficacite`, puis `dbt build --profiles-dir . --target dev --select +tag:efficacite`. Réconcilier les anomalies de `eff_conf_mapper`, `eff_conf_lieu_travail_sans_lieu_jumele` et `eff_conf_corp_emploi_indefini`. Comparer les heures et paiements avec Paie avant et après répartition. Pour une répartition locale, vérifier que les proportions par emploi et date totalisent 1 et que le lieu explicite du chèque reste prioritaire.
- Vérifier l’unicité de `eff_fact_indices_besoin` par lieu, année et indice. Comparer les voisins dans le même indice. Expliquer les écoles absentes de l’IMSE sans leur substituer l’ACP.
- Dans `reporting/human_resources/efficacite/efficacite.pbit`, contrôler les relations de `eff_report_indices_besoin` avec performance, écarts et voisins. Sélection unique synchronisée sur Efficacité, Comparable et Trajectoire, même si le segment est masqué. Pour une école et une année communes, changer d’indice doit préserver les effectifs, heures et taux. Vérifier les couleurs et infobulles avec les extrema de chaque échelle. `filter_key` seule ne distingue pas les indices.
