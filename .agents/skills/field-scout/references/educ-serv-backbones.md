# Education Service Backbones

## Primary Identifiers

Use current repo names:

- student permanent code: `code_perm`;
- GPI student id: `fiche`;
- school-year id: `id_eco`;
- school code: `eco`;
- school year: `annee` or `school_year`;
- population label: `population`.

Do not assume `sk_eleve`, `cod_perm`, or `cod_eco` exist. Search first; map to current identifiers only with evidence.

## Population Backbone

Start with:

- `models/marts/educ_serv/staging/populations/stg_populations_fgj.sql`
- `models/marts/educ_serv/staging/populations/custom/custom_fgj_populations.sql`
- `models/marts/educ_serv/adapters.yml`

The mandatory population adapter contract uses:

- `code_perm`
- `id_eco`
- `annee`

`stg_populations_fgj` unions mandatory populations and custom populations. Use it when a metric is about a student population, general education, adapted programs, preschool, primary, secondary, or CSS-specific population logic.

## Student-Year Backbone

Use `models/marts/educ_serv/staging/spine.sql` when the metric needs a student-population-school-year skeleton.

Use `models/marts/educ_serv/features/fact_yearly_student.sql` when the metric needs reusable yearly student filters such as:

- `code_perm`
- `fiche`
- `id_eco`
- `annee`
- `population`
- `eco`
- `ordre_ens`
- `classe`
- `niveau_scolaire`
- intervention/measure fields.

## School and Student Dimensions

Use:

- `models/marts/educ_serv/dimensions/dim_mapper_schools.sql` for `id_eco`, `annee`, `eco`, `cat_eco`, `school_friendly_name`, `annee_scolaire`;
- `models/marts/educ_serv/dimensions/dim_eleve.sql` for static student attributes.

Join friendly school dimensions late. In mart work, prefer facts or final reusable dimensions over staging. In dashboard work, prefer the filter table for slicer labels.

## Absences

Important files:

- `models/interfaces/gpi/i_gpm_e_abs.sql`
- `models/marts/educ_serv/staging/absences/stg_dim_absences_retards_inclusion.sql`
- `models/marts/educ_serv/features/absences/fact_absences_retards_daily.sql`
- `models/marts/educ_serv/features/absences/fact_absences_retards_sequence.sql`
- `models/dashboards/educ_serv/absenteeism/**`
- `models/dashboards/educ_serv/chronic_absenteeism/**`

Classic joins:

- absence source by `fiche`, `id_eco`, `date_abs`, `motif_abs`;
- inclusion/classification by `id_eco + motif_abs`;
- school labels late through `dim_mapper_schools`;
- chronic metrics join sequences to `spine` by `fiche + eco + school_year/annee + seqid`.

## Grades and Results

Important files:

- `models/interfaces/gpi/i_gpm_e_mat_ele.sql`
- `models/interfaces/gpi/i_gpm_e_obj.sql`
- `models/marts/educ_serv/staging/grades/stg_descr_mat.sql`
- `models/marts/educ_serv/staging/grades/stg_descr_comp.sql`
- `models/marts/educ_serv/features/grades/fact_resultat_*.sql`
- `models/dashboards/educ_serv/res_scolaires/**`
- `models/dashboards/educ_serv/suivi_resultats/**`

Common keys:

- student/school: `fiche + id_eco`;
- subject: `mat`, `id_mat_ele`, `grp`, `etat`;
- competency: `id_obj_mat`, `no_comp`;
- school-specific subject descriptions: `mat + id_eco`.

## Predictive Education Metrics

Important files:

- `models/interfaces/prodrome/i_core_models_reporting_probabilities.sql`
- `models/interfaces/prodrome/i_core_models_reporting_shap.sql`
- `seeds/dashboards/educ_serv/predictive_view_aggregated/schema.yml`
- `models/dashboards/educ_serv/predictive_view_aggregated/**`

Classic path:

1. Use `predictive_models_to_include` to whitelist `model + target`.
2. Join prodrome predictions by `fiche`.
3. Use `spine` for current-year `population` and `eco`.
4. Join `dim_mapper_schools` late for `school_friendly_name`.
5. Use `filter_key = hash(model, target, population, school)`.
