# Replay a review journal

Use this for a review that spans batches or needs an audit trail. Keep the protocol and raw exports in the authorized workspace. Use one UTF-8 JSON Lines journal per review. Append events instead of editing past decisions. Do not keep a second manual count

From the skill directory, run the offline tool with Python 3.9 or later. Replace the example path with the journal path. Use `-` for standard input. The tool writes only to standard output. Never redirect output to the journal

```sh
python3 tools/review.py review.jsonl
python3 tools/review.py --propose review.jsonl
```

The first command validates all events and returns a JSON snapshot. Fix the indicated line if validation fails. The second emits draft duplicate decisions, not a complete journal. Review each pair, add `reviewer` and append only confirmed decisions. Empty output means no new exact proposals, not proof of uniqueness

## Example

Fictional data for a format check, not evidence. These records yield one duplicate, one report, one study and one result

```jsonl
{"event":"search","id":"Q1","source":"Demo index","date":"2026-01-15","query":"sleep AND attention","pages":"1","hits":"2"}
{"event":"record","id":"R1","search":"Q1","title":"Demo trial","authors":"Lee","year":"2025","doi":"10.1234/example","edition":"final","source_id":"101"}
{"event":"record","id":"R2","search":"Q1","title":"Demo trial","authors":"Lee","year":"2025","doi":"https://doi.org/10.1234/example","edition":"final","source_id":"102"}
{"event":"decision","record":"R2","stage":"initial","decision":"duplicate","target":"R1","reviewer":"A","reason":"Same DOI and confirmed edition"}
{"event":"decision","record":"R1","stage":"full","decision":"included","reviewer":"A","report":"P1","studies":["S1"]}
{"event":"evidence","id":"E1","record":"R1","study":"S1","claim":"Longer sleep reduces errors","location":"Table 2","comparison":"8 h vs 6 h at day 7","result":"Mean difference -1 error","uncertainty":"95% CI -3 to 1","limits":"High attrition"}
```

## Append events

Use nonempty strings except for the list of study IDs. Omit unknown optional fields. Use `unknown` for an unresolved edition. Assign IDs within each event type. Do not recycle IDs

- `search`: give `id`, `source`, ISO `date` and exact `query`. Add `filters`, `pages`, `hits` and `gap` when available. Preserve failed searches even without records
- `record`: give `id`, an earlier `search` ID, `title` and `edition`. Add `authors`, `year`, `doi`, `source_id`, `library`, `attachment` or `url` where known. Preserve each hit even if another query found it
- `decision`: give `record`, `reviewer`, `stage` and `decision`. Use `initial` or `full` with `pending`, `excluded` or `duplicate`. For `full` you can also use `not retrieved` or `included`. Record a `reason` for each exclusion, duplicate, retrieval failure or revised decision. A duplicate needs a retained `target`. An inclusion needs a unique `report` and a list of `studies`. Reuse study IDs across reports only after verification
- `evidence`: use the fields in the example. Add `sample`, `outcome` or `attachment` if needed. The tool derives the report and edition. Give the exact location and distinguish missing information from failed access

## Interpret the snapshot

`candidates` compares each record with the first retained match for each key. An exact proposal requires a normalized DOI, title, authors, year and known edition to agree. A shared DOI or title alone calls for inspection. Different titles without a common DOI can escape detection. Check other identifiers and version relationships separately

`history` preserves all decisions. The last decision for a record controls `flow`. Keep independent reviewer assessments separate until adjudication. A new decision on an included record retires its previous results into `superseded` by ID. If the report remains eligible, extract fresh evidence from the original under new IDs

`flow` counts undecided records as pending. `full_pending` is part of `pending`. `sought` counts retained records at the full-text stage. Check [selection totals](search-strategy.md#reconcile-the-flow) and source gaps before synthesis. A study count reflects supplied links, not a test of sample independence
