# Automation

Four mechanisms, in rough order of how often you want them:

| Mechanism | Runs where | Use for |
|---|---|---|
| **GitHub App** | SimpleLocalize side | Standard GitHub repos — config file only, no workflow YAML |
| **GitHub Action / CLI in CI** | Your runner | Any CI, or workflows the App does not cover |
| **Automations** | SimpleLocalize side | In-platform reactions: auto-translate on change, publish after translation |
| **Webhooks** | Your endpoint | Notifying external systems |

## GitHub App

Connect a repo to a project, drop `simplelocalize-github.yml` in the repo root, and the platform
handles uploads, downloads, auto-translation, PRs and checks. Install from Project Settings →
GitHub App. Template: `assets/simplelocalize-github.yml`.

Prefer it over the CLI for ordinary repos: no secret to manage, no workflow to maintain, and it
adds PR checks the CLI has no equivalent for. Keep the CLI when the workflow is unusual.

### Minimal configuration

```yaml
upload:
  when:
    push:
  files:
    - path: "src/locales/en.json"
      format: "single-language-json"
      language-key: "en"
      options:
        - UPDATE_TRANSLATIONS

download:
  files:
    - path: "src/locales/{lang}.json"
      format: "single-language-json"

pull-request:
  title: "Update translations"
  head-branch: "simplelocalize-translations"
  labels:
    - translations
```

### Sections

**`upload`** — `when.push.branches`, `when.pull-request.types` (default `opened`, `synchronize`,
`reopened`) and `.branches`; `files[]` with `path` (required), `format` (required), `language-key`
(format-dependent), `options`, `tags`. Both triggers may be set at once.

**`download`** — `pull-branch` (base), `push-branch` (target); `files[]` with `path`, `format`,
`sort`, `options`, `language-keys`, `tags`.

**`pull-request`** — `title`, `body`, `base-branch`, `head-branch`, `assignees`, `labels`.

**`commit`** — `title`, supports `{languageCount}`.

**`auto-translate`** — `when` (same shape as upload), `language-keys`.

**`checks`** (beta) — `coverage` (missing translations), `acceptance` (unreviewed), `quality` (QA
issues, `min-severity: HIGH|MEDIUM|LOW`), each with `filter.language-keys`; plus
`hardcoded-strings` with `include`/`exclude` globs.

Path placeholders: `{lang}` and `{ns}`.

The sync-with-codebase combination is worth copying:

```yaml
options:
  - UPDATE_TRANSLATIONS
  - ACTIVATE_PRESENT_KEYS
  - DEPRECATE_NOT_PRESENT_KEYS
```

Keys that vanish from the code get flagged rather than deleted, and returning keys reactivate.

## GitHub Action

```yaml
name: Translations
on:
  push:
    branches: [main]

env:
  cli-version: '2.12.0'

jobs:
  translations:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Upload source translations
        uses: simplelocalize/github-action-cli@v4
        with:
          api-key: ${{ secrets.SIMPLELOCALIZE_API_KEY }}
          command: 'upload'
          cli-version: ${{ env.cli-version }}
          args: '--uploadPath ./locales/en.json --uploadFormat single-language-json --uploadLanguageKey en'

      - name: Auto-translate
        uses: simplelocalize/github-action-cli@v4
        with:
          api-key: ${{ secrets.SIMPLELOCALIZE_API_KEY }}
          command: 'auto-translate'
          cli-version: ${{ env.cli-version }}

      - name: Download translations
        uses: simplelocalize/github-action-cli@v4
        with:
          api-key: ${{ secrets.SIMPLELOCALIZE_API_KEY }}
          command: 'download'
          cli-version: ${{ env.cli-version }}
          args: '--downloadPath ./locales/{lang}.json --downloadFormat single-language-json'

      - name: Publish to hosting
        uses: simplelocalize/github-action-cli@v4
        with:
          api-key: ${{ secrets.SIMPLELOCALIZE_API_KEY }}
          command: 'publish'
          cli-version: ${{ env.cli-version }}
          args: '--environment _latest'
```

Notes: keep the key in a repository secret; pin `cli-version`; auto-translate is asynchronous, so a
download in the same run may miss translations that are still processing — either poll
`GET /api/v2/jobs`, or download in a later job.

## Any other CI

```bash
curl -s https://get.simplelocalize.io/2.12/install | bash
simplelocalize upload --apiKey "$SIMPLELOCALIZE_API_KEY" ...
```

AWS CodeBuild `buildspec.yml`:

```yaml
version: 0.1
phases:
  build:
    commands:
      - yarn build
      - curl -s https://get.simplelocalize.io/2.12/install | bash
      - simplelocalize upload
```

Works the same on GitLab CI, CircleCI, Travis, Jenkins.

## Automations (in-platform)

Settings → Automations. Trigger → action, evaluated top to bottom.

**Triggers**: "Translation change" (filterable by language, source — API/Web/CLI/integration — and
review status; defaults to changes in the default language) and "Auto-translation finished"
(filterable by job source).

**Actions**: clear translation, auto-translate strings, change review status, publish translations.
Actions take their own filters (language, review status, translated/untranslated). With no filter,
an action applies to all translations *other than* the one that triggered it.

Two recipes that cover most needs:

- *Translate on source change* — trigger "Translation change" on the default language, action
  "Auto-translate strings". **You must run auto-translation manually once per target language
  first**, so the automation knows which provider and language pair to use.
- *Publish after translation* — trigger "Auto-translation finished", action "Publish translations".
  Publication happens within a few minutes and is debounced when triggers cluster.

Behaviour: automations never trigger other automations; CLI/API changes are batched every few
seconds; each run writes an activity log entry; editor saves can opt out per save.

## Webhooks

Settings → Webhooks. `POST` to your URL on selected events, with invocation history (status, body,
timing) kept for debugging.

Payload shape:

```json
{
  "trigger": "CHANGE",
  "projectToken": "94a08da1fecbb6e8b46990538c7b50b2",
  "projectName": "My project",
  "accountName": "Jakub",
  "accountEmail": "jakub@simplelocalize.io",
  "changes": [
    { "action": "CREATE_KEY", "key": "hello-world" },
    { "action": "CHANGE_TRANSLATION", "key": "hello-world", "languageKey": "en", "newTranslation": "Hello World!" },
    { "action": "CHANGE_KEY", "oldKey": "hello-world", "newKey": "goodbye-world" },
    { "action": "DELETE_KEY", "key": "goodbye-world" }
  ]
}
```

| Trigger | Fires on | Extra fields |
|---|---|---|
| `CHANGE` | editor changes | `changes[]` |
| `AUTO_TRANSLATION_SUCCESS` | auto-translation job finished | `jobId`, `changes[]` |
| `PUBLICATION` | publication to `_latest` | |
| `ENVIRONMENT_PUBLICATION` | publication to `_production` or a custom environment | `environment` |

Change actions: `CREATE_KEY`, `DELETE_KEY`, `CHANGE_KEY` (`oldKey`/`newKey`), `CHANGE_TRANSLATION`
(`languageKey`, `newTranslation`).

Typical use: trigger a rebuild/redeploy on `ENVIRONMENT_PUBLICATION` for `_production`. Verify the
`projectToken` on receipt and treat the payload as untrusted input.

## MCP server

Exposes the API as tools for AI clients (Claude, Cursor, VS Code, Windsurf). Hosted at
`https://api.simplelocalize.io/mcp` (Streamable HTTP) — no local install.

```bash
# Sign in with a SimpleLocalize account (OAuth; works the same in claude.ai → Connectors)
claude mcp add --transport http simplelocalize https://api.simplelocalize.io/mcp

# Or with a Personal Access Token / Project API Key
claude mcp add --transport http simplelocalize https://api.simplelocalize.io/mcp \
  --header "Authorization: Bearer $SIMPLELOCALIZE_PERSONAL_TOKEN"
```

Signing in (OAuth) connects one project: on the consent screen the user picks the project and the
tools the app may use, and only those tools are listed and callable. A project created with
`create_project` through that connection is added to it automatically. With a Personal Access Token
tools work across all the user's projects: call `list_projects` first and pass `projectToken` to the
other tools, or send an `x-project-token` header to set a default project. With a Project API Key
tools work on that one project.
The older npm package `@simplelocalize/simplelocalize-mcp` (run with `npx`) is superseded by the
hosted server.

Covers translation keys, translations, screenshots, auto-translation, jobs and activity, glossary,
tags, languages, customers, hosting environments, file import/export in every current format, and
setup status (`get_setup_status`: which onboarding steps are done, plus the project token, default
language, languages, namespaces and CDN URLs an integration needs).

It also ships prompts, which clients show as ready-made commands (slash commands in Claude Code):

| Prompt | Argument | Does |
|---|---|---|
| `setup-project` | — | Walk through setting up the connected project in the current codebase |
| `localize-component` | `component` | Replace hardcoded text in one component with keys and create them in the project |
| `add-language` | `language` | Add a language to the project and the app |

Use it for conversational key management ("localize this component and push the keys"). Keep the
CLI for deterministic, repeatable file sync — that is not a job for an agent loop.
