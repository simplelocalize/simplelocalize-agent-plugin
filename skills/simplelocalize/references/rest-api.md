# SimpleLocalize REST API

Base URL: `https://api.simplelocalize.io`
OpenAPI: https://api.simplelocalize.io/openapi/docs · Swagger UI: https://api.simplelocalize.io/openapi/ui

This file is the working guide. For the exact parameters, request body and response shape of a
single endpoint, read `rest-api-endpoints.md` (generated from the spec).

## Authentication

Two credentials, two headers, two scopes:

```bash
# Project-scoped: translations, keys, languages, hosting, import/export, jobs
curl -H "X-SimpleLocalize-Token: $SIMPLELOCALIZE_API_KEY" ...

# Account-scoped: Projects API only (create/list projects)
curl -H "Authorization: $SIMPLELOCALIZE_PERSONAL_TOKEN" ...
```

- **Project API Key** — Settings → Credentials → API Key. Read **and write** on one project.
- **Personal Access Token** — account settings → Security. Max 5 per user.

The API Key is a write credential: keep it server-side, in CI secrets, or in an env var. Never put
it in client-side code, a public repo, or a file you generate. For end-user reads use the CDN
(`translation-hosting.md`), which needs no credential at all.

## Response envelope

Success responses wrap the payload:

```json
{ "msg": "OK", "status": 200, "data": { } }
```

Errors use the same outer shape:

```json
{ "status": 400, "msg": "Cannot find proper format for: multi-language-incorrect-value ..." }
```

Handled status codes: `400` bad request, `402` payment required (feature not on the current plan),
`403` forbidden, `404` not found, `409` conflict (e.g. a publication already running), `429` rate
limited, `500` server error.

## Rate limits

| Scope | Limit |
|---|---|
| Per IP | 60 req/min |
| Per project | 300 req/min |
| Import & export endpoints | 60 req/min per project |
| Publication endpoint | 10 req/min per project |

On `429`, wait and retry with a doubling delay. Browser callers can also see this as a CORS error,
because `OPTIONS` preflights count toward the limit. CORS is enabled on all API endpoints.

The last 1,000 API requests can be exported from project settings (owner only, ~5 min delay).

## Endpoint map

| Area | Endpoints |
|---|---|
| Translation keys | `GET/POST/PATCH/DELETE /api/v1/translation-keys`, `.../bulk`, `.../{id}`, `.../list`, `.../details`, `/api/v2/translation-keys/list` |
| Translations | `GET /api/v2/translations`, `PATCH /api/v2/translations`, `PATCH /api/v2/translations/bulk` |
| Languages | `GET/POST /api/v1/languages`, `GET/PATCH/DELETE /api/v1/languages/{languageKey}` |
| Import / export | `POST /api/v2/import`, `GET /api/v4/export`, `GET /api/v1/file-formats` (public — no auth, handy for checking which format strings the server accepts) |
| Hosting | `GET/POST /api/v2/environments`, `GET /api/v2/environments/{key}`, `POST /api/v2/environments/{key}/publish`, `PATCH /api/v1/hosting/custom-hosting` |
| Auto-translation | `POST /api/v2/jobs/auto-translate`, `GET /api/v2/jobs`, `GET /api/v2/jobs/{jobId}`, `POST /api/v1/auto-translate` |
| Projects | `GET/POST /api/v2/projects`, `GET /api/v2/project`, `/api/v1/projects/{projectToken}/contributors` |
| Tags | `GET/POST /api/v1/tags`, `PATCH/DELETE /api/v1/tags/{tagName}` |
| Glossary | `GET/POST/DELETE /api/v1/glossary` |
| Customers | `GET/POST /api/v1/customers`, `GET/PATCH/DELETE /api/v1/customers/{customerKey}` |
| Comments & suggestions (beta) | `GET/POST /api/v1/comments`, `GET/POST /api/v1/suggestions` |
| Activity | `GET /api/v1/activity`, `GET /api/v1/activity/{activityId}/changes` |
| Screenshots | `POST /api/v1/translation-keys/screenshots`, `.../file-upload`, `.../bulk` |

> The published guide at `/docs/api/auto-translate/` shows `/api/v1/jobs/...`. The spec, the CLI
> and the MCP server all use the **v2** paths above. The v1 paths still respond (they return
> `400 Missing header`, not `404`), so existing integrations keep working — but use v2 in new code.

## Worked examples

### Create a translation key

```bash
curl -X POST 'https://api.simplelocalize.io/api/v1/translation-keys' \
  -H "X-SimpleLocalize-Token: $SIMPLELOCALIZE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"key":"HELLO_WORLD","namespace":"common","description":"Homepage greeting"}'
```

Body fields: `key` (required), `namespace`, `description`, `codeDescription`, `tags`,
`charactersLimit`. `codeDescription` is visible to translators but not editable by them — the right
place for context lifted out of the codebase.

Bulk variant: `POST /api/v1/translation-keys/bulk`.

### Set a translation

```bash
curl -X PATCH 'https://api.simplelocalize.io/api/v2/translations' \
  -H "X-SimpleLocalize-Token: $SIMPLELOCALIZE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"key":"HELLO_WORLD","namespace":"common","language":"pl","text":"Witaj świecie"}'
```

Fields: `key`, `namespace`, `language`, `text`, `customerId`, `reviewStatus`
(`REVIEWED` | `NOT_REVIEWED`). Use `PATCH /api/v2/translations/bulk` for batches — far cheaper
against the rate limit than a loop of single updates.

### Query translations

```bash
curl -G 'https://api.simplelocalize.io/api/v2/translations' \
  -H "X-SimpleLocalize-Token: $SIMPLELOCALIZE_API_KEY" \
  --data-urlencode 'language=en' \
  --data-urlencode 'textStatus=EMPTY' \
  --data-urlencode 'size=500'
```

Filters: `key`, `namespace`, `language`, `customerId`, `baseOnly`, `text` (contains, min 3 chars,
capped at 10 results), `query` (text **or** key, same caps), `textStatus` (`EMPTY`/`NOT_EMPTY`),
`reviewStatus`, `page` (from 0), `size` (default 100, **max 2500**), `sortBy` (`lastModifiedAt`),
`sortOrder`.

> The docs site says max page size 500; the spec says 2500. Trust the spec, but page defensively.

### Delete keys

```bash
# single
curl -X DELETE 'https://api.simplelocalize.io/api/v1/translation-keys?key=HELLO_WORLD&namespace=common' \
  -H "X-SimpleLocalize-Token: $SIMPLELOCALIZE_API_KEY"

# bulk
curl -X DELETE 'https://api.simplelocalize.io/api/v1/translation-keys/bulk' \
  -H "X-SimpleLocalize-Token: $SIMPLELOCALIZE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"translationKeys":[{"key":"HELLO_WORLD","namespace":"common"},{"key":"SIGN_IN","namespace":""}]}'
```

Deleting a key deletes its translations in every language. Omitting `namespace` means the empty
namespace, not "any namespace".

### Import a file

```bash
curl -X POST \
  'https://api.simplelocalize.io/api/v2/import?uploadFormat=multi-language-json&importOptions=UPDATE_TRANSLATIONS' \
  -H "X-SimpleLocalize-Token: $SIMPLELOCALIZE_API_KEY" \
  -F file=@./locales/all-translations.json
```

Query params: `uploadFormat` (required), `languageKey`, `namespace`, `customerId`, `tags`,
`importOptions`. Multipart body field is `file`.

Response reports what was parsed:

```json
{ "numberOfKeysFound": 2137, "numberOfUniqueKeysFound": 1004,
  "foundLanguages": [{ "key": "pl", "name": "Polish" }] }
```

Like the CLI, import only fills empty translations unless `UPDATE_TRANSLATIONS` is set.

### Export files

```bash
curl -G 'https://api.simplelocalize.io/api/v4/export' \
  -H "X-SimpleLocalize-Token: $SIMPLELOCALIZE_API_KEY" \
  --data-urlencode 'downloadFormat=single-language-json' \
  --data-urlencode 'downloadOptions=SPLIT_BY_NAMESPACES'
```

Export does **not** stream the file — it returns CDN URLs to fetch:

```json
{ "msg": "OK", "status": 200,
  "data": { "files": [ { "url": "https://cdn.simplelocalize.io/<token>/snapshot_cc123/pl_PL.json",
                         "namespace": "", "language": "pl_PL" } ] } }
```

Params: `downloadFormat`, `downloadOptions`, `languageKeys`, `tags`, `languageOrder`, `customerId`,
`sort` (`DEFAULT`, `NEWEST_KEYS_FIRST`, `NEWEST_KEYS_LAST`, `NAMESPACES`, `IMPORT_ORDER`).

`/api/v3/export` still works (single `url`, `languageKey` singular, `exportOptions`) but v4 is the
one to use.

### Auto-translate

```bash
# start jobs
curl -X POST 'https://api.simplelocalize.io/api/v2/jobs/auto-translate' \
  -H "X-SimpleLocalize-Token: $SIMPLELOCALIZE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"targetProjectLanguage":"fr","targetLanguage":"FR","options":["USE_TRANSLATION_KEYS"]}'

# poll
curl 'https://api.simplelocalize.io/api/v2/jobs/<JOB_ID>' \
  -H "X-SimpleLocalize-Token: $SIMPLELOCALIZE_API_KEY"
```

Two different naming spaces, easy to mix up:

- `targetProjectLanguage` / `sourceProjectLanguage` — **your project's** language keys.
- `targetLanguage` / `sourceLanguage` — the **provider's** language codes (Google: `pt`;
  DeepL: `PT-BR`, `EN-GB`).

Options: `FORCE_REPLACE`, `USE_TRANSLATION_KEYS`, `AUTO_PUBLISH`. DeepL extras: `deeplGlossaryId`,
`deeplFormality` (`default` | `more` | `less`).

Jobs are asynchronous. `data` carries `jobId`, `progress` (0–1), `state` (`STARTED`, `SUCCESS`, …),
`message`, `started`, `metadata`. Poll `GET /api/v2/jobs/{jobId}`; don't poll faster than the rate
limit allows. `POST /api/v1/auto-translate` translates a single text synchronously instead.

### Publish to hosting

```bash
curl -X POST 'https://api.simplelocalize.io/api/v2/environments/_latest/publish' \
  -H "X-SimpleLocalize-Token: $SIMPLELOCALIZE_API_KEY"
```

Paid plans only. One publication at a time — a concurrent request returns an error. Publish once
per batch, never per key. `GET /api/v2/environments/{key}` returns `numberOfKeys`,
`numberOfLanguages`, `numberOfNonEmptyTranslations`, `createdAt` and the `resources` list; prefix
each `resources[].link` with `https://cdn.simplelocalize.io/` for a fetchable URL.

### Projects (Personal Token)

```bash
curl 'https://api.simplelocalize.io/api/v2/projects' \
  -H "Authorization: $SIMPLELOCALIZE_PERSONAL_TOKEN"

curl -X POST 'https://api.simplelocalize.io/api/v2/projects' \
  -H "Authorization: $SIMPLELOCALIZE_PERSONAL_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"My new project"}'
```

The response contains both `projectToken` and `apiKey` for the new project — the usual way to
bootstrap a project programmatically. `GET /api/v2/project` (singular, API Key auth) returns the
current project's details instead.

### Languages, tags, customers

```bash
curl -X POST 'https://api.simplelocalize.io/api/v1/languages' \
  -H "X-SimpleLocalize-Token: $SIMPLELOCALIZE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"key":"pl-PL","name":"Polish"}'
```

`key` max 20 chars (required), `name` max 200 chars. **Deleting a language deletes every
translation in it.** Customers: `key` max 40 chars, letters/digits/`-`/`_`, plus an optional
`description` (max 255); 25 per project on the Business plan.

## Helper script

`scripts/slapi.sh` wraps the auth header and base URL:

```bash
export SIMPLELOCALIZE_API_KEY=...
./scripts/slapi.sh GET  /api/v2/translations 'language=en&textStatus=EMPTY'
./scripts/slapi.sh POST /api/v1/translation-keys '' '{"key":"HELLO_WORLD"}'
```
