# Layout And Visuals

The reference dashboards are operational Power BI reports, not landing pages. They prioritize fast reading, consistent slicers, clear comparisons, and drill-down/detail pages.

## Canvas

Use these defaults:

- New dashboards: 1500px wide.
- Existing `absenteeism` extensions: preserve 1340px unless doing a deliberate restyle.
- Header/navigation height: about 90px.
- Long vertical pages are acceptable when a page has multiple sections.
- Do not cram unrelated charts into one viewport; use page length or another page.

## Page Anatomy

Use this page structure:

1. Full-width navigation at top.
2. Dashboard/page title or section title.
3. Short introduction/help block when useful.
4. Global slicer row.
5. Top-right stamper card.
6. KPI/card row or left KPI column.
7. Primary chart area.
8. Secondary breakdowns, distributions, concentration curves, forecast sections, or listings.
9. Footer with Sciance/client branding.

Retirement and chronic_absenteeism often place global slicers at the very top. Absenteeism places them lower under the introduction. For new dashboards, choose one placement and keep it consistent across pages; prefer the retirement/chronic consistency unless extending absenteeism.

## Titles And Subtitles

Use titles and subtitles as part of the visual structure, not as decoration:

- Page title: one clear title near the top of the page, under the navigation/header. It names the page question, for example volume, nature, concentration, forecast, or listing.
- Section title: placed inside or immediately above a framed section/card. It names the metric family shown in that section.
- Subtitle/helper line: placed under the section title or near the chart. It states the grain, denominator, comparison baseline, or filter scope in one short sentence.
- Chart title: keep it concise and metric-specific. Do not repeat the page title.
- Avoid free-floating text. Helper text should visually belong to the chart or section it explains.

Good helper text answers one of these questions:

- What population is included?
- What denominator is used?
- What comparison baseline is shown?
- Which filters affect this section?
- Why does this statistical curve or forecast not react to every slicer?

## Frames And Nested Cards

The reference style uses visual grouping to make scope clear. Reproduce that deliberately:

- Use an outer frame/card for a major page section.
- Put the section title, subtitle/helper text, KPI card, and chart inside the same outer frame when they share the same filter scope.
- Use a smaller nested card for the KPI when a large framed section contains both a KPI and a chart.
- Use separate sibling frames when two sections have different filter scopes, grains, or local slicers.
- Never let a local slicer appear to control a section outside its frame.
- Keep frame borders/backgrounds subtle; their job is to communicate grouping and filter scope, not to decorate the page.

Nested cards are useful when a page mixes global filters and local filters. The outer frame shows the scope of the section. The nested KPI card shows the selected aggregate within that scope. The chart next to it explains the distribution, trend, or comparison behind that aggregate.

## Filter Placement And Scope

Make filter scope visible:

- Global slicers belong in a consistent row near the top of every page, usually just below the title/helper block or inside the first top frame.
- Slicers that apply to every chart on the page should align horizontally and repeat in the same order across pages.
- Local slicers belong inside the frame of the section they control.
- A date-range slicer for a calculator section should sit inside that calculator frame, not in the global slicer row.
- A detail identifier slicer such as `fiche` should sit close to the listing table it filters.
- Forecast-specific slicers should sit in the forecast frame if the forecast table does not share the global filter grain.

If a slicer is disconnected or local-only, the frame and subtitle must make that clear. For new dashboards, prefer carrying `filter_key` into the table and using the global filter hub instead of relying on disconnected filters.

## Page Set

Start with a maximum of four pages:

- Overview/state: main trend and high-level KPIs.
- Nature/breakdown: dimension decomposition.
- Distribution/concentration/calculator: deeper analytic page.
- Listing/forecast: operational detail table or projection page.

Do not add pages because a source table exists. Add a page when it answers a distinct workflow question.

## Slicers

Global slicers should:

- be synchronized across pages;
- read from the filter hub where possible;
- use clear friendly labels;
- remain compact;
- avoid changing position from page to page;
- be single-select only when the metric definition requires it.

Common slicer sets:

- Education: `school_year` or `annee`, `school_friendly_name`, `population`, `category` or `event_kind`.
- HR: `job_group_category`, `workplace_name`, `employment_status_name`, `engagement_status_name`, `genre`, `school_year`.

Use local slicers only for page-specific grain, such as a date range on a calculator page, `fiche` on a student listing page, or `job_group_category` on a forecast page that intentionally does not share the global year filter.

## KPI Cards

Use cards for:

- selected school/CSS high-level rates
- current-year values
- selected-period averages
- average age, average duration, average sequence length
- count totals that are already prepared in SQL
- update/freshness display from `stamper`

Keep cards meaningful and few. A card should be paired with a nearby chart or section that explains the context.

## Charts

Use visual types by question:

- Line chart: time series, forecast vs observed, cumulative forecast, survival curve, hazard/instantaneous rate, Lorenz/concentration curve.
- Column chart: age distribution, absence counts, retirement counts, sequence length distribution.
- Bar chart: event reasons, categories, etapes, workplace/job group comparisons.
- Table: detail listings where users need identifiers, dates, duration, reason, school, or employee/student context.

Avoid chart logic that requires Power BI to reconstruct the metric from raw rows. If a chart needs a complex grain, create the SQL `pbi_table` at that grain first.

## Repeated Section Patterns

### KPI Plus Main Chart

Use for overview pages:

```text
left card/KPI column       right main line or bar chart
```

Examples:

- Absenteeism school absence-rate card plus daily absence-rate line chart.
- Chronic high-level cards plus trend lines.
- Retirement average/current-year cards plus historic line chart.

### Dimension Breakdown Blocks

Use for nature/breakdown pages:

```text
card for selected average/count
column or bar chart for the dimension
repeat per dimension
```

Retirement uses this for job group, engagement status, workplace, and employment status.

### Distribution And Concentration

Use for analytic pages:

- distribution charts for counts or sequence lengths;
- Lorenz/concentration line charts when SQL has already prepared percentiles and brackets;
- explanatory text for statistical curves that intentionally do not respond to all filters.

### Detail Listing

Use for operational follow-up:

- table visual
- optional local identifier slicer such as `fiche`
- only columns users need to identify, sort, and act
- relationship to the filter hub whenever the listing should respect global slicers

## Visual Style

Keep the dashboard restrained:

- Use the standard theme/palette from the reference PBIT family.
- Preserve Sciance and CSS branding resources.
- Prefer the dark blue navigation/header family used by retirement/chronic_absenteeism.
- Use neutral backgrounds and clear section dividers.
- Avoid decorative elements that do not encode state or structure.
- Keep page text short and specific to the metric.

## Common Copy Risks

When copying pages or visuals from an existing PBIT:

- update all `dashboard_name` filters on stamper visuals;
- update table names and query references;
- check slicer sync groups;
- remove hidden visuals or stale bookmarks from another dashboard;
- check for copied filters such as `dashboard_pevr` in a non-PEVR report;
- verify every visual still queries the intended table.
