# Verify the publication and the claim

## Identify the report

Match the exact title, author list, version, date and venue against the publisher or repository record. Follow the persistent identifier. A valid DOI can point to the wrong study, a protocol, an editorial or a notice. A PDF header proves neither identity nor completeness

Keep preprints, accepted manuscripts and final articles distinct. Check for changes in sample size, outcomes and conclusions. Cite the version you inspected. If a local file has no verifiable identifier, cite its filename and printed title. Never upload a private file to identify it

## Check status

For a result that matters to the answer, check the publisher page and linked notices. Use [Crossmark](https://www.crossref.org/services/crossmark/) where available. In biomedicine, follow [PubMed links between reports and notices](https://www.nlm.nih.gov/bsd/policy/errata.html). If necessary search the exact title and identifier with "correction", "retraction" and "expression of concern"

- Record the date and source of the check. Distinguish "no notice found in the records checked" from "status not checked". A search result or a missing flag cannot establish a clean record
- Read the notice. Link both records and identify the affected data or claim. Use corrected values and explain material changes. Do not silently substitute a new version for one the user asked about
- Do not use a retracted result as affirmative evidence. Preserve the report and reason in the selection record. You can still discuss what it claimed or why it was withdrawn
- An expression of concern is not a retraction. State the unresolved issue and show whether the conclusion depends on the disputed result

## Get a DOI trace

Use [trace.py](../tools/trace.py) for a first check of publication notices and direct citation links. Run it from the `papers` skill directory. Use `--help` for the limit and exit codes

```sh
python3 tools/trace.py '10.1016/S0140-6736(97)11096-0' --limit 3
python3 tools/trace.py 'https://doi.org/10.1103/PhysRevLett.116.061102' --limit 5
```

- Read `requests` for the source, URL, UTC check time and result of each request. The command sends the DOI to Crossref and OpenAlex. It does not send article text. Set `OPENALEX_API_KEY` if OpenAlex limits anonymous requests. The output omits the key
- Read `publication_status.notices` for Crossref `updated-by` records about the requested DOI. Keep all notice types and source dates. A `null` date means that the tool found no usable date. `updates_other_works` comes from `update-to`. It identifies works that this record updates, not notices against this record
- `notice_found` names evidence of a notice, not a verdict on each claim or on the current publication status. `no_notice_found` means no Crossref `updated-by` notice. `not_checked` means no usable Crossref record. `indeterminate` means that Crossref returned incomplete notice data without a usable notice
- Treat `openalex_retraction_flag` as a separate signal, not a notice. Inspect `ambiguities` for differences. In the first example, Crossref links a correction and a retraction. Read the notices and the publisher record to determine what changed. The absence of a notice or flag does not establish a clean record
- A citation edge goes from `citing` to `cited`. Outgoing edges use the OpenAlex work's reference IDs. Incoming edges use the first page of the OpenAlex `cites` filter. Only incoming edges include available metadata for the other work. Neither direction shows why one work cited another
- Read each direction's `indexed_count`, `truncated` and `gaps`. `truncated` reports the command's limit, not the index's coverage. A `null` value means the response does not establish whether the limit cut the list. An empty list after a failed request is not a zero count. The work's count and the filter's count can differ. Keep them separate

## Trace citations in both directions

Start with the exact sentence and its citation. Ask the reader to locate the original passage, table or proof. If it cites another source for that premise, follow the chain until you reach the observation. Stop at an inaccessible source or a circular chain and mark support as unverified

Check whether the population, outcome, effect direction, magnitude and certainty survived each retelling. Classify the link as direct support, partial support, background, contradiction or unresolved. If the primary source reports an association, a review that quotes it cannot turn that association into a causal effect

Look for later citations through a citation index when available. Otherwise search by title, authors and distinctive terms for replications, comments, corrections and responses. Report that this is a partial search. Read the citation context: mention, reuse of data, independent test and criticism are not interchangeable

For citation counts, record the index and date. Consider paper age, field and self-citations. Never sum counts across indexes. For independence and overlap use the [evidence table](synthesis.md#combine-results)
