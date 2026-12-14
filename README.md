<div align="center">

# Scientific Agent Kit

**Find scientific evidence and test the claims it supports (｡•̀ᴗ-)✧**

[![Agent Skill](https://img.shields.io/badge/Agent_Skill-6E56CF?style=flat)](https://agentskills.io)
![MCP](https://img.shields.io/badge/MCP-000000?style=flat)
![Nix](https://img.shields.io/badge/Nix-5277C3?style=flat&logo=nixos&logoColor=white)
![Bash](https://img.shields.io/badge/Bash-4EAA25?style=flat&logo=gnubash&logoColor=white)
[![workarounds](https://img.shields.io/badge/docs-workarounds-555?style=flat)](WORKAROUNDS.md)
[![license](https://img.shields.io/badge/MIT-3DA639?style=flat)](LICENSE)
[![ci](https://github.com/rokokol/scientific-agent-kit/actions/workflows/build.yml/badge.svg)](https://github.com/rokokol/scientific-agent-kit/actions/workflows/build.yml)
[![macos](https://github.com/rokokol/scientific-agent-kit/actions/workflows/macos.yml/badge.svg)](https://github.com/rokokol/scientific-agent-kit/actions/workflows/macos.yml)

</div>

Ask a question about a paper, request a summary or compare evidence across studies. The reader checks the original passage for follow-up questions and distinguishes reported results from its own calculations. Choose a brief, detailed, explanatory or technical [summary](skills/papers/references/reading.md). The agent saves notes only on request

The sources come from [paper-search-mcp](https://github.com/openags/paper-search-mcp), which reaches arXiv, PubMed, Semantic Scholar, OpenAlex, Crossref, bioRxiv and more through one MCP server or one CLI. This repository packages it for Nix, because the PyPI release breaks under the current MCP SDK and nixpkgs does not carry it, and ships a Home Manager module so the keys never enter a store path or a chat

For a [critical appraisal](skills/papers/references/methodology.md), ask which conclusions the design supports. For a [literature review](skills/papers/references/search-strategy.md), the agent tracks selection decisions and connects claims to the original results. It distinguishes independent studies from multiple reports of the same data

## Contents

- [Critical thinking in AGENTS.md](#critical-thinking-in-agentsmd)
- [Install the skills](#install-the-skills)
- [Install the sources](#install-the-sources)
- [Register paper search](#register-paper-search)
- [Connect Zotero](#connect-zotero)
- [Keys](#keys)
- [Checks](#checks)
- [Layout](#layout)

## Critical thinking in AGENTS.md

Copy the contents of [critical-thinking.md](critical-thinking.md) into your `AGENTS.md` to make critical checks part of everyday work. The block works without either skill, Home Manager or an MCP server

For example, if a service fails after an update, the block prompts the agent to check what else changed before it blames the update

If the [critical-thinking skill](skills/critical-thinking/SKILL.md) is available, the block tells the agent when to load it for a deeper analysis. The skill also works on its own

Start with what you notice. For example, [a change in the rules of a debate](skills/critical-thinking/references/guide-debate.md) may warrant a check of the original evidence requirement. For a failed deployment, [compare competing explanations](skills/critical-thinking/references/methods/competing-hypotheses.md) before you decide what to revert

The skill checks whether an apparent error has a legitimate explanation. It gives a concrete test or correction instead of a list of labels

## Install the skills

Choose [papers](skills/papers/SKILL.md) for scientific literature or [critical-thinking](skills/critical-thinking/SKILL.md) for everyday decisions. Each works independently. Use either command or both. Add `-g` for a user installation

```bash
npx skills add rokokol/scientific-agent-kit --skill papers
npx skills add rokokol/scientific-agent-kit --skill critical-thinking
```

With the Home Manager module below, select either skill or both independently of the server:

```nix
programs.papers.skills = {
  papers.enable = true;
  critical-thinking.enable = true;
};
```

Pass `config.programs.papers.enabledSkills` to your agent configuration. It maps each selected name to its directory and starts empty. The module does not install skills or choose a destination. Existing configurations can still read `programs.papers.skill` for the papers directory regardless of selection

For manual installation, clone the repository outside your agent's skills directory. Copy or link the selected subdirectory from `skills/` into `.agents/skills/` for clients that use that directory. If you installed the former standalone skill, point your existing link at `skills/papers/`

Ask the agent to summarize a paper or answer a question about a specific passage. These are instructions for the agent, not extra MCP commands. For a review across batches, the [offline journal](skills/papers/references/review.md) tracks search results, duplicate decisions and evidence by claim. It needs no database server. Use the [verification guide](skills/papers/references/verification.md) to check notices and trace citations. For each [study design](skills/papers/references/methodology.md), the agent checks what the methods support

## Install the sources

For remote literature searches, give `papers` access to the MCP server or the `paper-search` CLI. Neither is necessary for local files or `critical-thinking`

**With Nix**, the flake builds the PyPI release against nixpkgs' MCP SDK 1.x, which is what keeps the server importable:

```sh
nix build github:rokokol/scientific-agent-kit#paper-search-mcp
nix profile install github:rokokol/scientific-agent-kit#paper-search-mcp
```

Or declaratively, as a Home Manager module. The consumer adds the flake as an input and enables the module; `envFile` is optional and points both binaries at a file with the keys, rendered by whatever secret store the consumer runs:

```nix
{
  inputs.scientific-agent-kit = {
    url = "github:rokokol/scientific-agent-kit";
    inputs.nixpkgs.follows = "nixpkgs";
  };
}
```

```nix
{ inputs, ... }:
{
  imports = [ inputs.scientific-agent-kit.homeModules.default ];
  programs.papers = {
    enable = true;
    envFile = "/run/secrets/rendered/paper-search.env";
  };
}
```

An overlay is there too, `inputs.scientific-agent-kit.overlays.default`, for a consumer who reaches for `pkgs.paper-search-mcp`

**Without Nix**, install the release with the SDK pinned below 2, which upstream's own metadata does not do:

```sh
uv tool install --with "mcp<2" paper-search-mcp==0.1.4
```

> [!WARNING]
> Upstream's `download_with_fallback` tool tries Sci-Hub after the open-access routes, and that is on by default. Whether that belongs on your machine is your call, and the skill says so wherever a PDF came from that route; `use_scihub: false` on the call turns it off

## Register paper search

**With Home Manager**, enable `programs.mcp` and your client's MCP integration. The module registers `paper-search` with the configured `envFile`

**By hand**, add a stdio server named `paper-search` with command `paper-search-mcp`. Use the absolute path if your client does not inherit `PATH`

The MCP client chooses the tool namespace. Without the server, the reader can use the `paper-search` CLI

> [!NOTE]
> To read a PDF, the agent needs a compatible document reader. See the [reader instructions](skills/papers/references/reader.md#prompt) for retrieval options

## Connect Zotero

Use [Zotero MCP](https://github.com/54yyyu/zotero-mcp) to search your library and read attachments. With the module, set `programs.papers.zotero.enable = true`. This installs the server and registers `zotero` in the shared MCP list. It does not enable public paper search or install Zotero itself

Enabling the server does not choose a connection mode. For the local library, also set `ZOTERO_LOCAL=true` in the server environment. Without it, the server uses the Web API and needs an API key and library ID. In Home Manager, add this beside the enable option:

```nix
programs.papers.zotero.enable = true;
programs.mcp.servers.zotero.env.ZOTERO_LOCAL = "true";
```

To install only the server, use `nix profile install github:rokokol/scientific-agent-kit#zotero-mcp`. Register the command `zotero-mcp` with arguments `serve --transport stdio` and set `ZOTERO_NO_CLAUDE=1` in its environment. This tells the server not to read another client's configuration

Follow the [server configuration guide](https://github.com/54yyyu/zotero-mcp/blob/main/docs/configuration.md) for local or web access. For local reads, do not authorize writes. For web reads, give the server a key with read access only. The package does not enforce read-only access if you grant write credentials. The Nix package does not include the optional semantic index

To expose the duplicate tools as well, set `programs.papers.zotero.toolsets = "default,duplicates";`. Without this option, the module leaves the server's tool groups unchanged. See [Zotero MCP tool groups](https://github.com/54yyyu/zotero-mcp/blob/v0.18.0/docs/tools.md#tool-groups) for other values. Tool groups do not grant write access

## Keys

Every paper search source works without a key. Free keys change how well: a [Semantic Scholar](https://www.semanticscholar.org/product/api) key takes you off the anonymous pool shared by everyone, a [CORE](https://core.ac.uk/services/api) key stops its frequent 500s, and an email for [Unpaywall](https://unpaywall.org/products/api) turns on the open-access step of the download fallback, which is otherwise skipped. The server reads them from an env file: the path in `PAPER_SEARCH_MCP_ENV_FILE`, else `~/.config/paper-search-mcp/.env`

```sh
PAPER_SEARCH_MCP_SEMANTIC_SCHOLAR_API_KEY=...
PAPER_SEARCH_MCP_CORE_API_KEY=...
PAPER_SEARCH_MCP_UNPAYWALL_EMAIL=you@example.com
```

Keep that file out of the repository and out of the chat: the skill never asks for a key and never puts one on a command line. [references/sources.md](skills/papers/references/sources.md) lists the rest of the variables and what each source does without them

## Checks

```sh
nix develop -c ./check.sh
nix flake check
```

To change a guide table, edit its cards and run `python3 tools/card_index.py --write` from the repository root. Use `--help` for the metadata format. CI checks the result. The installed skill needs only Markdown

`check.sh` is the gate CI runs: the scripts lint, the tools pass their offline tests, the workflows are valid and pinned, the vendored checkers still match their lock, `SKILL.md` loads and every reference and link resolves, the changelog obeys its rules, every MCP tool and argument the documents name is one the packaged server advertises, and every source they route to is one its CLI lists. The vendored checkers and the document checks are each proven able to fail on a planted defect during the same run; the linters are trusted to fail. `nix flake check` builds the packages and asks each one for its help, offline

## Layout

```
skills/papers/            paper search, appraisal and synthesis
skills/papers/references/ methods, sources, reader instructions and local collections
skills/papers/tools/      PMC text, DOI handling, review journals and citation checks
skills/critical-thinking/ argument checks, guides and diagnostic cards
tools/card_index.py       guide generator for maintainers
critical-thinking.md      optional instructions for AGENTS.md
nix/                      packages and Home Manager module
flake.nix                 packages, module, overlay, development shell and checks
tests/mcp-tools.py    asks a stdio MCP server what tools it has and what arguments each takes
tests/test_*.py       unit tests the gate runs, with no request leaving the machine
check.sh              the gate, self-tested against planted defects
check-*.sh            vendored checkers, kept byte-equal to their source by vendor-sync.sh
WORKAROUNDS.md        what exists only because something upstream is broken, and how to tell when it can go
```
