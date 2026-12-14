# Scientific Agent Kit

This repository ships two skills from `skills/`: `papers` and `critical-thinking`. The root holds Nix packages, checks, developer tools, and documentation. Keep each skill installable on its own

## Runtime boundaries

`papers` uses paper-search MCP or CLI for public literature and Zotero MCP for the user's library. `critical-thinking` uses Markdown only: no MCP, Python, or network access

Put skill files under `.agents/skills/`. Do not add `.claude` paths or client-specific note configuration. Do not read the live Zotero database, change Zotero settings, or expose local API ports. Do not put keys or private paths in reports

`programs.papers.enabledSkills` maps names to skill paths. The module does not install skill files. `programs.papers.zotero.enable` adds the Zotero server to Home Manager's MCP list. Skill selection and MCP registration work independently

## Development

Run `CHECK_SKILL_NESTED=1 nix develop -c ./check.sh` and `nix flake check --no-write-lock-file` after a change. Run `./check-skill.sh --strict -n papers skills/papers` when you edit the papers skill

Card metadata lives in each card. Run `python3 tools/card_index.py --write` after you change a card's `observation` or `order`, then run `--check`. Never edit a generated `guide-*.md` table by hand

Keep the Zotero tool names in `skills/papers/references/library.md` equal to the names the server advertises. `checks.zotero-mcp` reads the stdio handshake and rejects a name that drifted
