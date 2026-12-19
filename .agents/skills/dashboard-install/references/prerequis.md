# Contrats partagés entre tableaux

Appliquer uniquement les sections indiquées par la fiche et les parents effectifs. Un mart activé en bloc peut aussi exiger des fichiers pour des modèles non sélectionnés. Vérifier les définitions de la version de Core installée.

## Populations FGJ

1. Dans le CSS, reprendre le dossier rendu `models/marts/educ_serv/staging/populations/`. Lire `models/marts/educ_serv/adapters.yml` et `stg_populations_fgj.sql` dans Core. Avec `is_context_core: false`, fournir les modèles locaux attendus par `source_or_ref`.
2. Vérifier que le modèle de diagnostic est présent et activé dans le projet de développement. Certains CSS le désactivent après installation. Construire `dbt build --profiles-dir . --target dev --select +bootstrap_population`. Examiner les nombres de codes permanents distincts par école, année, statut, ordre, classe, classification, distribution et groupe repère. Identifier les écoles hors périmètre, les groupes spéciaux et les valeurs nulles. Confronter les totaux aux effectifs GPI.
3. Partir des inscriptions actives de `i_gpm_e_dan`, relier `i_gpm_t_eco` sur `id_eco` et `i_gpm_e_ele` sur `fiche`. Adapter les cinq requêtes selon les règles confirmées du CSS. Les codes internes d’un autre CSS ne constituent pas une règle.

| Modèle CSS | Population à isoler |
| --- | --- |
| `stg_ele_prescolaire` | Préscolaire, y compris les groupes Passe-Partout retenus |
| `stg_ele_primaire_reg` | Primaire régulier |
| `stg_ele_primaire_adapt` | Primaire adapté |
| `stg_ele_secondaire_reg` | Secondaire régulier |
| `stg_ele_secondaire_adapt` | Secondaire adapté |

4. Retourner les trois colonnes `code_perm, id_eco, annee`, non nulles et uniques ensemble. Une population réellement absente peut renvoyer zéro ligne avec les types prévus. Contrôler les chevauchements entre populations et les inscriptions écartées, y compris les `NULL` exclus par `NOT IN`. Expliquer les écarts par école et année avant de valider.
5. Construire `dbt build --profiles-dir . --target dev --select +stg_populations_fgj`. Vérifier ensuite `spine` et, si utilisé, `fact_yearly_student` qui retient `seqid = 1`. Une mobilité entre écoles peut changer les totaux annuels.

## Statuts Paie

Créer les CSV dans `seeds/marts/human_resources/` du CSS. Vérifier types, noms et tests dans le `schema.yml` Core du même chemin. Les exemples du template servent à extraire les codes. Les libellés seuls ne suffisent pas à décider de leur classification.

- **États d’emploi** — extraire `etat_empl, descr` de `PAI_TAB_ETAT_EMPL` via `analyses/bootstrap/get_etat_empl.sql`. Dans la copie CSS, retirer le commentaire SQL invalide introduit par `#` et la colonne d’aide `rel_empl_comm`. Le résultat initial est incomplet. Produire `etat_empl.csv` avec l’en-tête ci-dessous et compléter les indicateurs 0/1 avec les RH.
- **Engagements** — extraire les codes de `PAI_TAB_STAT_ENG` avec `analyses/bootstrap/get_stat_eng.sql`. Valider le statut régulier `is_reg` et produire `stat_eng.csv`.

```csv
etat_empl,descr,etat_actif,empl_retr,empl_cong,cong_lt,empl_resi,type_duration,valid_from,valid_until
```

```csv
stat_eng,descr,is_reg,valid_from,valid_until
```

Renseigner les bornes en années selon le contrat, début inclus et fin exclue. Vérifier qu’un code ne correspond qu’à une ligne par année dans les dimensions annuelles. Comparer les valeurs de `i_pai_hemp.etat` et `stat_eng` aux codes couverts. Une jointure interne peut supprimer silencieusement les lignes inconnues. Charger les fichiers utiles avec `dbt seed --profiles-dir . --target dev --select etat_empl stat_eng` et contrôler `dim_employment_status_yearly` et `dim_engagement_status_yearly` selon les dépendances.
