---
name: simplelocalize
description: Manage software translations with SimpleLocalize (simplelocalize.io) — upload and download translation files, configure simplelocalize.yml and the SimpleLocalize CLI, call the REST API, serve translations from the Translation Hosting CDN, run auto-translation, and wire i18n libraries (i18next, next-intl, vue-i18n, Angular, Android, iOS, Flutter, Spring) to a SimpleLocalize project. Use whenever a task mentions SimpleLocalize, simplelocalize.yml, cdn.simplelocalize.io, api.simplelocalize.io, or "sync/push/pull translations" against a translation management platform.
---

# SimpleLocalize

SimpleLocalize is a translation management platform. A **project** holds **translation keys**;
each key has one **translation** per **language**. You push source strings up from your codebase,
translators (or machine translation) fill in the other languages, and you pull the finished
translations back down as files — or serve them straight from a CDN.

## Pick the right access layer first

This is the decision that shapes everything else. Three layers, three jobs:

| Layer | Use it for | Auth | Rate limit |
|---|---|---|---|
| **CLI** (`simplelocalize`) | File sync in dev and CI/CD. The default choice. | Project API Key | inherits API limits |
| **REST API** (`api.simplelocalize.io`) | Programmatic key/translation management, custom integrations, server-side. | Project API Key or Personal Token | 60 req/min per IP, 300 req/min per project |
| **Translation Hosting CDN** (`cdn.simplelocalize.io`) | Serving translations to end users at runtime. | none (public project token in URL) | none |

Rules that follow from the table:

- **Never fetch translations for end users through the REST API.** It is rate-limited and it
  requires the API Key, which also grants write access. Use Translation Hosting instead.
- **Never ship the API Key to a browser, mobile app, or any public repo.** It is a write
  credential. The CDN needs only the project token, which is safe to expose.
- Prefer the CLI over hand-rolled API calls for anything file-shaped — it already handles
  `{lang}`/`{ns}` placeholders, format conversion, and multi-file uploads.
- If the `simplelocalize` MCP tools are available in this session (installed with this plugin),
  use them instead of curl for conversational key and translation management — creating keys
  while localizing a component, filling or reviewing translations, starting auto-translation.

## Credentials

| Credential | Header | Scope | Where |
|---|---|---|---|
| **Project API Key** | `X-SimpleLocalize-Token` | one project, read + write | Settings → Credentials → API Key |
| **Personal Access Token** | `Authorization` | account-wide (Projects API) | account settings → Security (max 5) |
| **Project token** | — (in CDN URL) | one project, public read | Settings → Credentials |

Read the key from the environment (`SIMPLELOCALIZE_API_KEY`), never inline it into a committed
file. In CI use a repository secret. If a user pastes a key into the conversation, use it for the
task but do not write it into any file you create.

On a developer machine, `simplelocalize login` (CLI 2.13+) replaces the exported key: the user
approves the CLI in a browser and picks a project, and the key is stored per project in
`~/.simplelocalize/credentials.json`. It needs the user at the browser, so ask them to run it
rather than running it yourself. The CLI takes the first key it finds: `--apiKey`, then `apiKey`
in `simplelocalize.yml`, then `SIMPLELOCALIZE_API_KEY`, then the stored login — the
`projectToken` field in `simplelocalize.yml` picks which stored login (see `references/cli.md`).

## Most common tasks

Install the CLI (macOS/Linux/WSL; see `references/cli.md` for Windows and npm):

```bash
curl -s https://get.simplelocalize.io/2.12/install | bash
```

**Push source strings up, pull translations back down** — the core loop:

```bash
# upload English source file
simplelocalize upload \
  --apiKey "$SIMPLELOCALIZE_API_KEY" \
  --uploadPath ./locales/en.json \
  --uploadFormat single-language-json \
  --uploadLanguageKey en

# download every language into ./locales/<lang>.json
simplelocalize download \
  --apiKey "$SIMPLELOCALIZE_API_KEY" \
  --downloadPath ./locales/{lang}.json \
  --downloadFormat single-language-json
```

**Machine-translate what is missing**, then publish to the CDN:

```bash
simplelocalize auto-translate --apiKey "$SIMPLELOCALIZE_API_KEY" --languageKeys de,fr,es
simplelocalize publish --apiKey "$SIMPLELOCALIZE_API_KEY" --environment _latest
```

**Fetch translations at runtime** (no auth, no rate limit):

```
https://cdn.simplelocalize.io/{projectToken}/_production/{languageKey}
```

**Check project state**: `simplelocalize status --apiKey "$SIMPLELOCALIZE_API_KEY"`

Four defaults worth knowing before you run anything:

- Upload **adds keys and fills empty translations only**. To overwrite existing text you must pass
  `--update` (i.e. the `UPDATE_TRANSLATIONS` option). This surprises people constantly.
- Upload without `--uploadLanguageKey` (and without `{lang}` in the path) imports **keys with no
  translation text**. Always set the language.
- Editor changes are **not live until published**. `publish` pushes to `_latest`; production is a
  second, separate publish to `_production`.
- `purge` deletes every key, translation, and language in the project. It is irreversible —
  confirm with the user before running it, and never pass `--force` on your own initiative.

## Core concepts

- **Language key** — up to 20 chars, letters/digits/dash/underscore, **case-sensitive** (`en` ≠ `EN`).
  Conventionally ISO 639-1 (`en`, `de`) or locale-style (`en_GB`, `pt-BR`). One language per project
  can be **default**: it is the auto-translation source and the hosting fallback.
- **Namespace** — groups keys by feature/page/module (`common`, `checkout`). Part of key identity:
  the same key text in two namespaces is two different keys.
- **Tag** — free-form label on a key, many-to-many. Used for filtering, per-tag exports, tag-based
  CDN publishing, and translator permissions.
- **Customer** — Business-plan override layer: a customer-specific translation for the same key and
  language, falling back to the base translation when absent.
- **Environment** — a hosting snapshot. `_latest` (short cache, for testing) and `_production`
  (long cache) exist by default; custom ones can be added. Publishing is one-way.
- **Review status** — `REVIEWED` / `NOT_REVIEWED` per translation.
- **Pluralization** — stored as **ICU MessageFormat** (`{count, plural, one {...} other {...}}`)
  regardless of source format, and converted back on export. `other` is mandatory.

## Reference files

Load only what the task needs.

| File | Read it when |
|---|---|
| `references/cli.md` | Any CLI command, flag, `simplelocalize.yml`, key extraction, CI/CD, install problems |
| `references/rest-api.md` | Calling the API: auth, conventions, rate limits, worked curl examples |
| `references/rest-api-endpoints.md` | Exact parameters/body/response of a specific endpoint (generated from OpenAPI) |
| `references/translation-hosting.md` | CDN URLs, environments, publishing, tag/customer resources, hosting settings |
| `references/file-formats.md` | Choosing or debugging a file format; framework → format mapping |
| `references/options.md` | Import/export/auto-translation option flags (`UPDATE_TRANSLATIONS`, `WRITE_NESTED`, …) |
| `references/concepts.md` | Languages, namespaces, tags, customers, plurals/ICU, universal placeholders, glossary |
| `references/integrations.md` | Wiring a specific i18n library, framework, IDE, or design tool |
| `references/automation.md` | GitHub App/Action, webhooks, in-app automations, MCP server |
| `references/recipes.md` | End-to-end workflows: first-time setup, CI pipeline, cross-platform, migration |

Templates in `assets/`: `simplelocalize.yml`, `simplelocalize-github.yml`, `openapi.json`.
Helper in `scripts/`: `slapi.sh` (authenticated curl wrapper).

## Working notes

- The **OpenAPI spec is the source of truth** when it disagrees with the docs site. Known drift:
  the auto-translation guide documents `/api/v1/jobs/...`, while the spec, the CLI and the MCP
  server all use `/api/v2/jobs/auto-translate`, `/api/v2/jobs`, `/api/v2/jobs/{jobId}`. The v1
  paths still respond, so old code is not broken — but write **v2** in anything new.
  The spec's `uploadFormat`/`downloadFormat` enums are incomplete; `references/file-formats.md`
  carries the full 34-value list, and `GET /api/v1/file-formats` (public, no auth) confirms it live.
- Verify a format string against `references/file-formats.md` before running an upload. An unknown
  format fails with `Cannot find proper format for: <value>`.
- Publishing is expensive and rate-limited to 10 req/min per project. Do not publish in a loop;
  publish once at the end of a batch of changes.
- On `429`, back off and retry with a doubling delay rather than hammering the endpoint.
