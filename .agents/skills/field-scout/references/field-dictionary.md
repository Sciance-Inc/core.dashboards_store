# Dictionnaire des champs de Core

Chercher un terme métier, un synonyme ou un nom SQL. Chaque lien mène au modèle qui expose les champs. Vérifier la révision installée et les substitutions du CSS avant de recommander une jointure. Pour un terme absent, suivre les [recettes de recherche](search-recipes.md).

## Élèves et écoles · GPI

| Terme métier | Champs exposés | Modèle | Grain et précautions |
| --- | --- | --- | --- |
| Élève, code permanent, numéro de fiche | `code_perm`, `fiche`, `genre` | [dim_eleve] | Une paire code permanent et fiche GPI. Pour rattacher une inscription, retrouver aussi son école et son année. |
| Inscription, population FGJ, changement d’école | `code_perm`, `fiche`, `id_eco`, `annee`, `population`, `seqid` | [spine] | Plusieurs écoles possibles par élève et année. Le rang suit la date de début décroissante. |
| Classe, ordre d’enseignement, âge au 30 septembre, redoublement | `fiche`, `id_eco`, `annee`, `classe`, `ordre_ens`, `age_30_sept`, `is_doubleur` | [fact_yearly_student] | Le profil annuel retient `seqid = 1` dans la population. Pour suivre toutes les inscriptions, revenir à `spine`. |
| École, établissement, année scolaire | `id_eco`, `annee`, `eco`, `school_friendly_name`, `annee_scolaire` | [dim_mapper_schools] | Joindre sur l’identifiant école-année `id_eco`. Si seul le code local `eco` est disponible, tenir compte de l’année et vérifier l’unicité. |
| Code officiel MEQ, code local GPI | `eco_off`, `eco`, `annee`, `id_eco`, `nom_eco` | [i_gpm_t_eco] | La correspondance avec le ministère utilise `eco_off` et `annee`. Vérifier combien de codes locaux correspondent. |
| Défavorisation, IMSE, seuil de faible revenu, SFR | `id_eco`, `annee`, `ordre_ens`, `diffusion`, `imse`, `rang_imse`, `sfr`, `rang_sfr` | [fact_indices_defavorisation] | Conserver l’ordre d’enseignement par école et année. Distinguer la valeur de l’indice de son rang et vérifier la diffusion. |

## Assiduité, résultats et prédiction

| Terme métier | Champs exposés | Modèle | Grain et précautions |
| --- | --- | --- | --- |
| Absence, retard, proportion des périodes | `fiche`, `id_eco`, `school_year`, `date_abs`, `event_kind`, `is_aggregate_kind`, `prct_observed_periods_over_expected` | [fact_absences_retards_daily] | Par élève, école et jour, choisir le détail par type (0) ou la ligne « tous types » (1). Les additionner compte deux fois les mêmes événements. |
| Note d’étape, réussite par matière | `fiche`, `id_eco`, `annee`, `code_matiere`, `groupe_matiere`, `etape`, `res_etape_num`, `is_reussite` | [fact_resultat_etape_matiere] | Conserver la matière, le groupe et l’étape. La réussite peut valoir R, E ou N/A. |
| Bilan, résultat final, échec, reprise | `fiche`, `id_eco`, `annee`, `code_matiere`, `groupe_matiere`, `res_num_som`, `is_echec`, `is_reprise` | [fact_resultat_bilan_matiere] | Résultat par matière et groupe. Vérifier les reprises avant de compter les élèves. |
| Niveau de risque, prédiction Prodrome | `fiche`, `model`, `target`, `risk_level_french` | [i_core_models_reporting_probabilities] | Sélectionner le modèle et la cible autorisés avant de joindre la fiche. Cette interface n’expose aucune année. |

## Personnel et paie

| Terme métier | Champs exposés | Modèle | Grain et précautions |
| --- | --- | --- | --- |
| Employé, matricule, dernière paie | `matr`, `last_pay_date` | [dim_employees] | Le matricule identifie la personne. Une personne peut occuper plusieurs emplois. |
| Affectation, corps d’emploi, statut d’engagement | `matr`, `ref_empl`, `corp_empl`, `etat_empl`, `stat_eng`, `lieu_trav`, `date_eff`, `date_fin` | [stg_activity_history] | Joindre la personne et la référence d’emploi, puis sélectionner la période couvrant la date étudiée. |
| Emploi principal, effectif annuel du personnel | `matr`, `school_year`, `ref_empl`, `is_main_job`, `lieu_trav` | [fact_activity_yearly] | Plusieurs emplois possibles par personne et année. Vérifier le nombre d’emplois principaux avant de compter les personnes. |
| Lieu de travail, établissement de paie | `workplace`, `workplace_name` | [dim_mapper_workplace] | Relier `lieu_trav` à `workplace`. Le code école GPI relève d’une autre nomenclature. |
| Paiement, chèque, montant, unités payées | `matr`, `ref_empl`, `no_cheq`, `no_seq`, `code_pmnt`, `date_cheq`, `mnt`, `nb_unit` | [i_pai_hchq_pmnt] | Ligne de paiement. Vérifier les codes inclus et la période avant de totaliser les montants. |

## Efficacité · rapprochement GPI et paie

| Terme métier | Champs exposés | Modèle | Grain et précautions |
| --- | --- | --- | --- |
| IMSE du lieu jumelé | `lieu_jumele`, `annee`, `type_indice`, `cohort_difficulty_score` | [stg_eff_imse] | La seed `eff_ecole_gpi_to_lieu_jumele` relie `ecole_gpi` à `eco`. Le score retient le rang maximal diffusé par lieu et année. |
| Indice de besoin, difficulté de cohorte, ACP, extension | `lieu_jumele`, `annee`, `type_indice`, `cohort_difficulty_score` | [eff_fact_indices_besoin] | Vérifier l’unicité par lieu, année et type d’indice après l’union des indices. |
| Filtre du lieu jumelé, comparabilité | `filter_key`, `annee`, `nom_lieu_jumele`, `is_school_comparable` | [eff_report_filtres] | La clé est calculée sur l’année et le lieu jumelé. L’année courante est exclue. |
| Effectif, taux de réussite, heures par élève | `filter_key`, `type_indice`, `nb_totaux_eleve`, `taux_reussite`, `ratio_heure_ele` | [eff_report_perf_ecole] | Sélectionner un seul `type_indice` en plus de la clé de filtre. Les effectifs se répètent entre indices. |

[dim_eleve]: ../../../../models/marts/educ_serv/dimensions/dim_eleve.sql
[spine]: ../../../../models/marts/educ_serv/staging/spine.sql
[fact_yearly_student]: ../../../../models/marts/educ_serv/features/fact_yearly_student.sql
[dim_mapper_schools]: ../../../../models/marts/educ_serv/dimensions/dim_mapper_schools.sql
[i_gpm_t_eco]: ../../../../models/interfaces/gpi/i_gpm_t_eco.sql
[fact_indices_defavorisation]: ../../../../models/marts/educ_serv/features/fact_indices_defavorisation.sql
[fact_absences_retards_daily]: ../../../../models/marts/educ_serv/features/absences/fact_absences_retards_daily.sql
[fact_resultat_etape_matiere]: ../../../../models/marts/educ_serv/features/grades/fact_resultat_etape_matiere.sql
[fact_resultat_bilan_matiere]: ../../../../models/marts/educ_serv/features/grades/fact_resultat_bilan_matiere.sql
[i_core_models_reporting_probabilities]: ../../../../models/interfaces/prodrome/i_core_models_reporting_probabilities.sql
[dim_employees]: ../../../../models/marts/human_resources/dimensions/dim_employees.sql
[stg_activity_history]: ../../../../models/marts/human_resources/staging/activity/stg_activity_history.sql
[fact_activity_yearly]: ../../../../models/marts/human_resources/features/activity/fact_activity_yearly.sql
[dim_mapper_workplace]: ../../../../models/marts/human_resources/dimensions/mappers/dim_mapper_workplace.sql
[i_pai_hchq_pmnt]: ../../../../models/interfaces/paie/i_pai_hchq_pmnt.sql
[stg_eff_imse]: ../../../../models/dashboards/human_resources/efficacite/staging/stg_eff_imse.sql
[eff_fact_indices_besoin]: ../../../../models/dashboards/human_resources/efficacite/features/base/eff_fact_indices_besoin.sql
[eff_report_filtres]: ../../../../models/dashboards/human_resources/efficacite/pbi_tables/filtres/eff_report_filtres.sql
[eff_report_perf_ecole]: ../../../../models/dashboards/human_resources/efficacite/pbi_tables/eff_report_perf_ecole.sql
