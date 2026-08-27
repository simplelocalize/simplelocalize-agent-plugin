# SimpleLocalize Agent Skill

A [Claude Code](https://claude.com/claude-code) skill that teaches an AI agent how to work with
[SimpleLocalize](https://simplelocalize.io) — the CLI, the REST API, the Translation Hosting CDN,
file formats, and the framework integrations around them.

Give an agent this skill and it can set up a localization workflow, wire an i18n library to a
project, write CI pipelines, and call the API correctly — without guessing at flags or inventing
endpoints.

## What it covers

| Area | Contents |
|---|---|
| **CLI** | Every command and flag (from the v2.11.2 sources), `simplelocalize.yml`, key extraction, CI/CD, troubleshooting |
| **REST API** | Auth, rate limits, response envelope, worked examples, plus a full endpoint reference generated from the OpenAPI spec |
| **Translation Hosting** | CDN URL structure, environments, publishing, tag- and customer-scoped resources |
| **File formats** | All 33 formats, framework → format mapping, per-format gotchas |
| **Options** | Every import/export/auto-translation option flag |
| **Concepts** | Keys, namespaces, tags, customers, languages, ICU plurals, universal placeholders, glossary |
| **Integrations** | i18next, next-intl, vue-i18n, Angular, Android, iOS, Flutter, Spring, VS Code, IntelliJ, Figma |
| **Automation** | GitHub App, GitHub Action, webhooks, in-platform automations, MCP server |
| **Recipes** | 12 end-to-end workflows: onboarding, CI, migration, cross-platform, recovery |

## Install

Claude Code discovers skills in `~/.claude/skills/` (personal) or `.claude/skills/` (project):

```bash
git clone https://github.com/<you>/simplelocalize-claude-skill ~/.claude/skills/simplelocalize
```

Or as a submodule in a project:

```bash
git submodule add https://github.com/<you>/simplelocalize-claude-skill .claude/skills/simplelocalize
```

The agent loads `SKILL.md` when a task mentions SimpleLocalize, and pulls in individual reference
files only as needed.

## Layout

```
SKILL.md                             entry point: decision rules, credentials, common tasks
references/
  cli.md                             commands, flags, config file, extraction, troubleshooting
  rest-api.md                        API guide with worked curl examples
  rest-api-endpoints.md              generated endpoint reference (58 operations)
  translation-hosting.md             CDN, environments, publishing
  file-formats.md                    all formats + framework mapping
  options.md                         import/export/auto-translation flags
  concepts.md                        domain model, ICU plurals, universal placeholders
  integrations.md                    per-framework wiring
  automation.md                      GitHub App/Action, webhooks, automations, MCP
  recipes.md                         end-to-end workflows
scripts/
  generate_api_reference.py          regenerate the endpoint reference from OpenAPI
  slapi.sh                           authenticated curl wrapper
assets/
  simplelocalize.yml                 annotated CLI config template
  simplelocalize-github.yml          annotated GitHub App config template
  openapi.json                       vendored OpenAPI spec
```

## Keeping it current

The endpoint reference is generated, not hand-written:

```bash
python3 scripts/generate_api_reference.py --fetch   # download a fresh spec and rebuild
python3 scripts/generate_api_reference.py           # rebuild from the vendored spec
```

Commit the resulting `assets/openapi.json` and `references/rest-api-endpoints.md` together.

The prose references were written against the docs at `simplelocalize.io/docs/`, CLI v2.11.2, and
OpenAPI spec `362fa2c_2026-08-27`. When the platform changes, update the affected reference file —
`SKILL.md` should stay small.

## Notes on accuracy

Where the docs site and the OpenAPI spec disagree, the skill follows the spec and says so. Known
drift, both flagged in `SKILL.md`:

- The auto-translation guide documents `/api/v1/jobs/...`, while the spec, the CLI and the MCP
  server use `/api/v2/jobs/auto-translate`, `/api/v2/jobs`, `/api/v2/jobs/{jobId}`. The v1 paths
  still respond, so nothing is broken — the skill recommends v2 for new code.
- The spec's `uploadFormat`/`downloadFormat` enums omit several supported formats (XLIFF, ARB,
  markdown, CSV, `xcloc` and others). `references/file-formats.md` carries the complete 33-value
  list, taken from the server's `FileFormat` enum and cross-checked against the public
  `GET /api/v1/file-formats` endpoint.

## Using the API helper

```bash
export SIMPLELOCALIZE_API_KEY=...
./scripts/slapi.sh GET  /api/v2/translations 'language=en&textStatus=EMPTY'
./scripts/slapi.sh POST /api/v1/translation-keys '' '{"key":"HELLO_WORLD"}'

export SIMPLELOCALIZE_PERSONAL_TOKEN=...
SL_AUTH=personal ./scripts/slapi.sh GET /api/v2/projects
```

The project API key grants **write** access. Keep it in an environment variable or a CI secret —
never in client-side code or a committed file. End-user reads belong on the CDN, which needs no
credential.

## Links

- Platform: https://simplelocalize.io
- Docs: https://simplelocalize.io/docs/
- OpenAPI: https://api.simplelocalize.io/openapi/docs · UI: https://api.simplelocalize.io/openapi/ui
- CLI: https://github.com/simplelocalize/simplelocalize-cli
- MCP server: https://github.com/simplelocalize/simplelocalize-mcp-server

## License

MIT
