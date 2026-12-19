# Gabarit Contract

`reporting/gabarit_tdb/gabarit.pbit` is the only Power BI package this skill treats as an authoritative automation target. Other PBIT/PBIX files may be inspected, but write operations must be classified more conservatively unless they match this contract.

## Current Gabarit Shape

Observed package:

- path: `reporting/gabarit_tdb/gabarit.pbit`
- ZIP entries: 14
- has `UnappliedChanges`
- does not have `DataMashup`
- has `DataModelSchema`
- has `Report/Layout`
- has `DiagramLayout`, `Settings`, `Metadata`, `SecurityBindings`
- has iconpack custom visual resources
- has registered resources for info icon and Sciance logo
- has a shared theme at `Report/StaticResources/SharedResources/BaseThemes/CY22SU11.json`

Observed model:

- table `stamper`
- table `table`, the placeholder import table
- table `Suffixe du schéma`
- table `_anonymousMapper`
- local date table for `stamper.run_ended_at`
- one relationship: `stamper.run_ended_at -> LocalDateTable...Date`

Observed layout:

- section `vue 1`, 1340 x 1380, 14 visual containers
- section `Page 1`, 1280 x 720, empty
- page navigator
- title/section shapes
- helper textbox with placeholder `Describe the dashoard / vue`
- stamper card
- two slicers
- footer text/logo

## Required Members

The gabarit must contain these members for write operations:

- `DataModelSchema`
- `Report/Layout`
- `UnappliedChanges`
- `Version`
- `[Content_Types].xml`
- `Settings`
- `Metadata`
- `SecurityBindings`

`SecurityBindings` must be copied unchanged. Do not parse or rewrite it.

## Required Encodings

The known gabarit uses UTF-16 little-endian JSON for:

- `DataModelSchema`
- `Report/Layout`
- `UnappliedChanges`
- `DiagramLayout`
- `Settings`
- `Metadata`

Theme JSON is UTF-8 or UTF-8 with BOM. Binary resources must be copied byte-for-byte unless replacing a known resource.

## Required JSON Paths

For schema suffix patches:

```text
DataModelSchema.model.tables[name="Suffixe du schéma"].partitions[*].source.expression
UnappliedChanges.queries[name="Suffixe du schéma"].text
```

For placeholder table patches:

```text
DataModelSchema.model.tables[name="table"].partitions[*].source.expression
UnappliedChanges.queries[name="table"].text
```

For helper text patches:

```text
Report/Layout.sections[*].visualContainers[*].config
  -> JSON string
  -> singleVisual.visualType == "textbox"
  -> singleVisual.objects.general[*].properties.paragraphs[*].textRuns[*].value
```

For title/subtitle shape text:

```text
Report/Layout.sections[*].visualContainers[*].config
  -> JSON string
  -> singleVisual.visualType == "shape"
  -> singleVisual.objects.text[*].properties.text.expr.Literal.Value
```

For visual movement:

```text
Report/Layout.sections[*].visualContainers[*].x/y/z/width/height
Report/Layout.sections[*].visualContainers[*].config
  -> JSON string
  -> layouts[*].position.x/y/z/width/height
```

Both outer visual container coordinates and nested `config.layouts[*].position` should stay synchronized.

Keep the stamper literal in the visual filter and its cached query synchronized. Inspect both paths after every change.

```text
Report/Layout.sections[*].visualContainers[*].filters
  -> JSON string/list
  -> filter where expression column is stamper.dashboard_name
  -> filter.Where[*].Condition.In.Values[*].Literal.Value
Report/Layout.sections[*].visualContainers[*].query
  -> Commands[*].SemanticQueryDataShapeCommand.Query.Where[*].Condition.In.Values[*].Literal.Value
```

## Required Power Query Pattern

The placeholder import query should keep this structure:

```powerquery
NOM_TABLE = "nom_de_la_table",
nom_du_schema = Text.Combine({#"Préfixe du schéma", #"Suffixe du schéma"}),
base_de_donnees = Sql.Database(#"Ip du serveur", #"Nom de la base de données"),
donnees_source = base_de_donnees{[Schema=nom_du_schema, Item=NOM_TABLE]}[Data]
```

The stamper query should keep this structure:

```powerquery
stamper = Source{[Schema=Text.Combine({#"Préfixe du schéma", "_metadata"}),Item="stamper"]}[Data]
```

## If The Contract Fails

If any required member/path is missing:

- do not patch;
- produce an inspection report;
- explain which precondition is missing;
- recommend Power BI Desktop or a manual gabarit refresh.
