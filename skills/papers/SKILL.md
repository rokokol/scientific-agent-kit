---
name: papers
description: "Find, read and critically appraise scientific papers. Answer questions about a specific text, compare studies or research a claim. Use for a DOI, arXiv ID, local paper, Zotero export or collection. Triggers: find papers, preprint, PubMed, literature review, systematic review, meta-analysis, related work, explain this equation, check a citation, retraction, risk of bias, найди статьи, перескажи статью, вопрос по статье, объясни формулу, разбери таблицу, проверь методологию, проверь цитату, отозвали статью, сравни исследования, что говорят исследования, обзор литературы, по моим статьям, конспект статьи"
license: MIT
---

# Papers

Start with the user's question. Distinguish what one paper says from what the evidence across studies supports. Use the language of the conversation. Do not fetch a paper just to identify it or search the literature to answer a question about a supplied text

For the user's Zotero library, use the configured [Zotero MCP server](references/library.md) first. Use the same evidence rules for an export or supplied files. A library record alone does not give access to the paper

## Choose the task

- **lookup** — Resolve a title, DOI, PMID, URL or arXiv ID with [identifiers](references/sources.md#identifiers). Check the title, authors and version against the record. Return the matching record and link. If several versions could change the answer, identify the ambiguity
- **search** — Use the [search strategy](references/search-strategy.md) to find candidates. Give a shortlist with identifiers, years, venues, publication types and a reason for each selection. State coverage and gaps
- **summarize** — Request a [summary](references/reading.md#summarize) of one paper. Match the depth and focus to the user's purpose
- **ask** — Send the exact question and the same paper version to a reader for a [targeted answer](references/reading.md#ask). A follow-up needs the relevant original passage, not a reconstruction from the previous answer
- **appraise** — Assess a specific result with the [appraisal procedure](#assess-a-claim). Report what it establishes and what the design cannot settle
- **compare** — For a supplied set, follow the [synthesis guide](references/synthesis.md) on common axes. Do not silently expand the set
- **research** — For "what does the research say?", combine a [focused search](references/search-strategy.md), appraisal of decisive results and [synthesis](references/synthesis.md). Seek contrary evidence even when the question favors one answer
- **systematic** — Use the [full protocol and selection record](references/search-strategy.md) before synthesis. A ranked shortlist is not a systematic review. Report any departure from the protocol
- **collection** — For a question across a Zotero collection or a folder of papers, use the [library guide](references/library.md) to select the records and the [synthesis guide](references/synthesis.md) to compare the results. Do not treat a library search as coverage of the whole literature

## Assess a claim

1. Preserve the exact claim and the strongest plausible alternative. [Verify the report and citations](references/verification.md) before you rely on the result. For a question about journal scope, legitimacy or rank, use the [venue guide](references/venues.md)
2. Choose the [method for the design](references/methodology.md). Pass the relevant checks to the reader with the claim. Use [statistical checks](references/statistics.md) for quantitative claims and [benchmark checks](references/computational.md) for computational experiments
3. Check [funding, protocol changes and selective reporting](references/conflicts.md). Apply the same criteria to results for and against the claim. Keep the report, study and independent sample distinct
4. Lead with the answer the evidence supports. For each material concern give a location, observation, consequence and remaining uncertainty. Explain what would change the verdict. Never replace that reasoning with a score, citation count or journal rank

## Read one report

Use [the reader instructions](references/reader.md) for **summarize** and **ask**. Pass the original question, purpose, exact source and version. Use an isolated reader to keep full texts out of the main conversation. If delegation is unavailable, apply the same procedure directly and retrieve only the necessary sections. Use one reader at a time unless the user requests parallel work, then at most three to limit requests

Keep the original file available for follow-ups. Read a supplied file locally. Only look up its public record if the task requires external verification and the user permits the lookup. For remote papers, discover available MCP tools or consult CLI help. Keep credentials out of prompts and reports. Use the [source guide](references/sources.md) and save downloads under `~/.cache/papers/`. If neither the tools nor a local copy can supply the text, say what is missing. Never invent a citation or infer a result from a title

Lead with any restriction on access that affects the answer. Preserve the reader's source locations. An abstract can support a summary of the abstract, not claims about unobserved methods or tables
