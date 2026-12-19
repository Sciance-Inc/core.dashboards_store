# Package Members

Power BI `.pbit` and `.pbix` files are package archives, but the internal members are not all equally editable.

## Common Members

Known gabarit members:

```text
Version
[Content_Types].xml
UnappliedChanges
DataModelSchema
DiagramLayout
Report/Layout
Settings
Metadata
Report/CustomVisuals/iconpack/package.json
Report/CustomVisuals/iconpack/resources/iconpack.pbiviz.json
Report/StaticResources/RegisteredResources/info_(3)2281496784931627.png
Report/StaticResources/RegisteredResources/Sciance_logo_square_clear8969391295988702.png
Report/StaticResources/SharedResources/BaseThemes/CY22SU11.json
SecurityBindings
```

Known absenteeism members differ by having `DataMashup` and not `UnappliedChanges`.

## Encoding Rules

Use a decoder that tries:

1. UTF-16 little-endian
2. UTF-8 with BOM
3. UTF-8
4. Latin-1 only for diagnostic output

Expected encodings:

- `DataModelSchema`: UTF-16LE JSON
- `Report/Layout`: UTF-16LE JSON
- `UnappliedChanges`: UTF-16LE JSON when present
- `DiagramLayout`: UTF-16LE JSON
- `Settings`: UTF-16LE JSON
- `Metadata`: UTF-16LE JSON
- `Report/StaticResources/SharedResources/BaseThemes/*.json`: UTF-8 or UTF-8-SIG JSON
- PNG/custom visual/SecurityBindings: binary or non-target package content

When rewriting modified JSON members, write them as UTF-16LE for the main Power BI JSON members.

## DataModelSchema

Useful paths:

```text
model.tables[*]
model.tables[*].columns[*]
model.tables[*].measures[*]
model.tables[*].partitions[*].source.expression
model.relationships[*]
model.expressions[*]
model.queryGroups[*]
model.annotations[*]
```

Allowed writes are limited to known scalar patches. Do not hand-build a full tabular model.

## Report/Layout

Useful paths:

```text
sections[*].name
sections[*].displayName
sections[*].ordinal
sections[*].width
sections[*].height
sections[*].visualContainers[*].x/y/z/width/height
sections[*].visualContainers[*].config
sections[*].visualContainers[*].filters
config
resourcePackages[*].resourcePackage.items[*]
```

`visualContainers[*].config`, `visualContainers[*].filters`, and `layout.config` are usually JSON strings embedded inside JSON. Parse them before patching, then stringify them again.

## Visual Config

Common paths after `json.loads(visualContainer.config)`:

```text
name
layouts[*].position
singleVisual.visualType
singleVisual.objects
singleVisual.vcObjects
singleVisual.projections
singleVisual.prototypeQuery
singleVisualGroup.displayName
parentGroupName
```

Known simple visual types in the gabarit:

- `shape`
- `textbox`
- `image`
- `card`
- `slicer`
- `pageNavigator`
- `unknown` wrappers/groups

## Resources

`Report/Layout.resourcePackages` maps logical packages to package files:

```text
SharedResources -> Report/StaticResources/SharedResources/<path>
RegisteredResources -> Report/StaticResources/RegisteredResources/<path>
iconpack -> Report/CustomVisuals/iconpack/resources/<path>
```

Image visuals often reference:

```text
singleVisual.objects.general[*].properties.imageUrl.expr.ResourcePackageItem
  PackageName
  PackageType
  ItemName
```

Do not replace resources unless the reference mapping is understood and validated after repack.

## DataMashup

Treat `DataMashup` as read-only.

In the inspected absenteeism file, `DataMashup` starts with:

```text
offset 0: u32 little-endian = 0
offset 4: u32 little-endian = embedded ZIP length
offset 8: embedded ZIP
```

The embedded ZIP can contain:

```text
Config/Package.xml
[Content_Types].xml
Formulas/Section1.m
```

There may be additional bytes/XML after the embedded ZIP. Do not rewrite it directly.

## PBIX Caution

PBIX files may contain model/data members that are binary or not represented by parseable JSON. This skill may inspect PBIX packages, but write operations are not allowed unless the PBIX matches the gabarit-style parseable contract and the user accepts Desktop validation requirements.
