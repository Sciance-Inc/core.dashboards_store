---
name: dashboard-install
description: Installer, activer ou remettre en service un tableau de bord Core existant dans un projet CSS. Utiliser pour un premier déploiement, la préparation des seeds et adaptateurs locaux, les surcharges dbt, la validation des données et le raccordement Power BI. Includes bootstrapping Efficacité, school mappings, payroll and student populations.
---

# Installer un tableau de bord dans un CSS

Travailler dans le dépôt du CSS. Pour créer un nouveau tableau dans Core, utiliser [pbit-create](../pbit-create/SKILL.md).

## Choisir la fiche

Ouvrir la fiche du tableau demandé et celles de ses dépendances techniques. Appliquer le parcours commun ci-dessous avec les paramètres de la fiche. Les chemins de modèles et de seeds se lisent depuis le projet indiqué. Les noms SQL donnés sont les noms dbt avant alias.

| Domaine | Fiches |
| --- | --- |
| Ressources humaines | [Efficacité](references/efficacite.md) · [Personnel actif](references/emp_actif.md) · [Absences](references/emp_abs.md) · [Congés](references/emp_conge.md) · [Démissions](references/resignation.md) · [Retraite](references/retirement.md) · [Paramètres RH](references/parametres_rh.md) |
| Services éducatifs | [Effectifs](references/effectif_css.md) · [Absences](references/absenteeism.md) · [Absentéisme chronique](references/chronic_absenteeism.md) · [Diplomation](references/diplome.md) · [Prédiction agrégée](references/predictive_view_aggregated.md) · [Épreuves](references/res_epreuves.md) · [Résultats scolaires](references/res_scolaires.md) · [Suivi des résultats](references/suivi_resultats.md) |
| Organisation scolaire | [Anomalies](references/anomalies.md) |
| Direction générale | [PEVR](references/pevr.md) |

## 1. Établir le périmètre

- Relever la version Core épinglée et installée, les dépendances locales, le nom du projet CSS et les modifications en cours. Comparer les contrats de cette révision à la fiche. Utiliser le package de la révision cible pour les chemins, les exemples et les colonnes. Exécuter `dbt deps` si nécessaire en respectant les versions du CSS. Ne jamais éditer `dbt_packages`.
- Inventorier ce qui existe sous `models/`, `seeds/`, `analyses/bootstrap/`, `tests/` et dans les sections `models`, `seeds`, `vars` de `dbt_project.yml`. Distinguer les contrats manquants, vides, déjà alimentés et surchargés. Comparer les clés avant de compléter un CSV. Garder les choix métier et les exceptions locales.
- Vérifier le profil, la cible de développement, la base et le schéma personnel avant toute écriture. Respecter les restrictions sur la connexion, la CI, les publications et les fichiers Power BI. Ne jamais afficher de secrets.

## 2. Activer les dépendances

Dans `models.core_dashboards_store` du CSS, mettre `+enabled: true` sur les branches `interfaces.<source>`, `marts.<mart>` et `dashboards.<domaine>.<tableau>` indiquées. Ajouter les branches absentes du template. Conserver les activations existantes. Pour un CSS à liste restreinte, suivre les parents du manifeste et activer les nœuds nécessaires jusque dans les seeds. Ne pas élargir tout le package par défaut.

- Renseigner `vars.database_<source>` avec le nom SQL qualifié utilisé par les interfaces. Conserver `vars.is_context_core: false`. Pour GPI, contrôler `vars.interfaces.gpi.max_etapes` et `max_periodes` sur les données du CSS. Vérifier la période de conservation des absences et notes dans `vars.marts.educ_serv.recency`.
- Activer les modèles locaux requis sous `models.<projet_css>`. Pour une surcharge de même nom, désactiver uniquement le modèle correspondant sous Core. Vérifier les tags, le schéma et le stamper local des tables de rapport. Appliquer [dbt-model](../dbt-model/SKILL.md) aux changements SQL.
- dbt analyse aussi les fichiers hors sélection. Pour un CSS neuf sans GPI, désactiver les populations et le modèle Anomalies locaux inutilisés. Si Efficacité est absente, conserver hors des chemins analysés les exemples inutilisés `analyses/bootstrap/get_eff_ecole_gpi_to_lieu_jumele.sql` (GPI) et `get_eff_lieu_trav_to_lieu_jumele.sql` (Paie) dont la source est inactive. Ne pas déplacer une analyse utilisée par un autre tableau. Vérifier les variables des autres analyses.

## 3. Préparer les données

Consulter les [contrats communs](references/prerequis.md) pour les populations FGJ, les états d’emploi et les statuts d’engagement. Distinguer les seeds nécessaires au chargement du projet complet des parents du seul tableau sélectionné.

- Partir du template CSS **rendu** avec Cookiecutter pour les fichiers manquants. Les marqueurs `{% raw %}` et `{% endraw %}` du gabarit n’appartiennent pas au projet généré. Conserver les colonnes, l’ordre, les types et les tests du `schema.yml` Core. Préserver les zéros initiaux. Traiter les lignes d’exemple et les fichiers réduits à un en-tête comme des données à compléter.
- Pour chaque extraction, compiler l’analyse ciblée puis exécuter son SELECT compilé sur la source autorisée. Exporter le résultat en CSV UTF-8 séparé par des virgules. Contrôler les clés, les valeurs inconnues et les dates. Faire confirmer les règles métier non déductibles. Conserver les identifiants individuels hors des seeds de configuration.
- Les seeds consultées par `adapter.get_relation` échappent au graphe des `ref()`. Les charger explicitement avant la construction, puis vérifier leur schéma physique et la branche choisie dans les logs. Une ancienne table encore présente peut modifier le résultat.

## 4. Vérifier, construire puis raccorder

Depuis la racine CSS, adapter le profil, le tag et les noms de seeds de cet exemple pour le suivi des résultats avec deux listes personnalisées. Exécuter les deux premières commandes avant de matérialiser. Vérifier dans `target/manifest.json` les parents, le package actif, la base, le schéma et l’alias des sorties. Une sélection vide ou un parent désactivé doit être corrigé.

```sh
dbt parse --profiles-dir . --target dev
dbt ls --profiles-dir . --target dev --select +tag:suivi_resultats --output path
dbt seed --profiles-dir . --target dev --select custom_matiere custom_tracked_courses
dbt build --profiles-dir . --target dev --select +tag:suivi_resultats
```

Ne sélectionner que les seeds présentes et requises. Omettre la commande de seed séparée si toutes les seeds sont des parents directs ou transitifs gérés par le build et qu’aucune étape préparatoire ne les utilise. Pour une nouvelle configuration, contrôler les lignes chargées avant de poursuivre. Ne pas utiliser de rafraîchissement complet par défaut.

1. Lire les résultats des tests et les avertissements. Vérifier aussi les contrôles métier de la fiche sur un échantillon et les totaux de référence. Une compilation réussie ne valide pas les données.
2. Repérer le PBIT dans `reporting/` de Core et toute version CSS existante. Pour un raccordement autorisé, utiliser les paramètres serveur, base et schéma attendus par les requêtes M et les alias réels. Préserver le fichier local. Appliquer [pbit-review](../pbit-review/SKILL.md) pour les relations, mesures, segments, actualisation, horodatage et droits RLS. Pour une modification demandée, suivre [pbit-edit](../pbit-edit/SKILL.md).
3. Rendre compte des fichiers modifiés, des règles à confirmer, des volumes, des exclusions, des tests exécutés et des étapes non vérifiées. Séparer la validation dbt, l’ouverture Desktop et la publication. Le passage en production dépend du périmètre demandé et de la procédure du CSS.
