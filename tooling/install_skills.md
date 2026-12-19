# Installer les skills Core dans un CSS

[Guide de configuration en français](docs/content/fr/2.installation/6.skills.md) · [Setup guide in English](docs/content/en/2.installation/6.skills.md)

Dans Core, les skills sont déjà versionnés dans [`.agents/skills`](../.agents/skills). Pour un projet CSS, lancer ces commandes depuis le dossier contenant son `dbt_project.yml` avec Python 3.

```sh
dbt deps
python dbt_packages/core_dashboards_store/tooling/install_skills.py
```

Sous Windows natif, utiliser `py` si nécessaire. Le script crée un lien relatif par skill sous Linux, macOS ou WSL et des jonctions sous Windows. Exécuter la commande dans le même environnement que Codex. Rouvrir la session depuis le projet CSS pour découvrir les skills.

Les liens suivent le chemin du package Core installé. Après `dbt clean`, exécuter `dbt deps` pour restaurer la cible. Relancer le script pour ajouter les nouveaux skills. Il conserve les liens corrects et refuse de remplacer un dossier ou un lien différent.

Pour un projet existant, reprendre dans le `.gitignore` local les six entrées du template sous `/.agents/skills/` pour `dashboard-install`, `field-scout`, `dbt-model`, `pbit-create`, `pbit-edit` et `pbit-review`. Si la révision épinglée est antérieure aux skills, utiliser une révision qui les contient ou lancer `python ../core.dashboards_store/tooling/install_skills.py` depuis le CSS avec une copie locale de Core. Dans ce dernier cas les liens suivent cette copie. Pour changer de source, retirer uniquement les liens créés précédemment après vérification de leur cible.

Pour déployer un tableau existant, demander par exemple « `$dashboard-install` Prépare Efficacité pour ce CSS et vérifie les seeds et les adaptateurs ». Chaque tableau dispose de sa [fiche de déploiement](../.agents/skills/dashboard-install/SKILL.md).

Cette installation est facultative. Les commandes dbt et le déploiement fonctionnent indépendamment des skills.
