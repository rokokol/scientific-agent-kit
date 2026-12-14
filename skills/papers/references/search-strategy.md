# Search and selection

## Choose the scope

For a shortlist, give the question, sources searched and any important gap. For a focused research answer, keep the query history and reasons for material exclusions. For a systematic review, keep the complete records below and show the selection flow. For a comparison of supplied papers, state that restriction and skip discovery

If the user asks about their library, [search that library](library.md#read-with-zotero-mcp) instead of public databases. State which collections the search covered. Do not treat a library search as coverage of the field

Before a systematic search, specify the question, eligibility rules, outcomes, source coverage, languages, dates, stopping rule and intended synthesis. Resolve ambiguities that would change eligibility with the user. Separate a protocol written now from a registration that preceded the work. Record any amendment with its reason and reapply it across the set

## Build and test the search

1. Split the question into concepts. For interventions use population, intervention, comparator, outcome and follow-up. For systems use workload, method, baseline, metric and deployment conditions. Do not require every concept in the query if it hides eligible reports
2. Collect synonyms, older terms, abbreviations, translations and database subject headings. Combine alternatives within a concept and intersect concepts where the index supports it. Otherwise run separate queries. Translate the strategy for each [source](sources.md#sources-by-area) rather than assume identical syntax
3. If an eligible report is already known, check whether the query retrieves it. Diagnose missed synonyms, coverage and filters. A successful pilot does not establish completeness
4. Search neutrally first. Add targeted queries for failed replications, harms, null findings and rival explanations. Search relevant registries, preprints or proceedings to reduce publication bias. Trace [references and later citations](verification.md#trace-citations-in-both-directions)
5. Compare coverage with the plan. Check whether each tool returned all pages, a ranked subset or an error. When a result cap prevents coverage, use an export or a source with pagination if available. Otherwise disclose the cap and narrow the claim

Example: for caffeine and attention, combine caffeine with vigilance or sustained attention. Search separately for withdrawal, habitual intake and sleep deprivation. A study that only reverses withdrawal may not answer a question about benefits for nonusers

## Keep the selection record

For repeatable counts, use the [review journal](review.md) in the review workspace. Otherwise use a table in the workspace or response. Keep it across batches. Preserve one search row per actual query and a link from each retrieved record to its search. Keep an existing export rather than transcribe it

| Search ID | Source and date | Exact query and filters | Pages or cap | Hits reported | Records obtained | Failure or gap |
|---|---|---|---|---|---|---|

Do not invent a total if the interface only gives a subset. Retain all source IDs when you merge duplicates. For library results, [preserve the source links](library.md#preserve-identity) before you count records. Match DOI or other stable IDs first. Use title, authors and date to identify possible matches for inspection. Keep distinct reports of one study separate

| Record ID | Search IDs | Report ID and version | Study ID if known | Stage | Decision | Reason or duplicate target |
|---|---|---|---|---|---|---|

- Screen titles and abstracts first. Keep uncertain cases for the full text. Do not exclude a record because its abstract omits the outcome
- For each decision record the stage and one of: duplicate, pending, excluded, not retrieved, included. Each duplicate points to its retained record. Each exclusion names the failed criterion. Track failed access separately from exclusion
- In a systematic review, arrange independent decisions on full-text eligibility and resolve disagreements against the protocol. If only one reviewer is available, disclose that limitation. Do not present repeated runs by one model as independent human review
- Link included reports to the [evidence table](synthesis.md#combine-results). Permit several studies per report and several reports per study. Keep uncertain overlap visible

## Reconcile the flow

Derive counts from the record, not from memory. Account for all obtained records after duplicate removal, initial exclusions, reports sought, unavailable reports, full-text exclusions and included reports. Show pending cases separately. Count distinct studies from the links to reports, not from the number of DOIs

Example: 12 records minus 2 duplicates leave 10 for initial screening. Exclude 4 and seek 6 reports. If 1 is unavailable and 2 fail full-text criteria, 3 reports remain. If 2 describe the same trial and the third describes another, there are 2 studies

If counts do not reconcile or selection remains incomplete, identify the gap and label the result provisional. For a systematic review return the protocol, search record, exclusion reasons, evidence table and limitations with the synthesis. Use [PRISMA](https://www.prisma-statement.org/prisma-2020-statement) for reporting and [Cochrane chapter 4](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-04) for search and selection
