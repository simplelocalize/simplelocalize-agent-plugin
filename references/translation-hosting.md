# Translation Hosting (CDN)

A CDN for translation files. **No authentication, no rate limit**, JSON only. This is the correct
way to deliver translations to end users — browsers, mobile apps, anything client-side. The REST
API is not.

Base URL: `https://cdn.simplelocalize.io`

## How it works

Editor → publish → **`_latest`** → publish → **`_production`** (→ custom environments).

Translations only appear on the CDN after a publication. Editing in the Translation Editor changes
nothing that is being served; the Hosting tab shows the count of unpublished changes.

Publishing is one-way. The only path backwards is a hosting rollback, which restores a previous
publication into `_latest`.

## URL structure

```
https://cdn.simplelocalize.io/{projectToken}/{environment}/{resource}
```

- `{projectToken}` — Settings → Credentials. Public by design; safe to ship in client code.
- `{environment}` — `_latest`, `_production`, or a custom environment key.

| Resource | Returns |
|---|---|
| `_index` | all languages, all translations |
| `{languageKey}` | one language |
| `{languageKey}/{namespace}` | one language, one namespace |
| `_languages` | language list with `key`, `name`, `isDefault`, `icon` |
| `_tags` | tag list (tag-based publishing must be enabled) |
| `_tag/{tag}/{languageKey}` | one tag, one language |
| `_tag/{tag}/{languageKey}/{namespace}` | one tag, one language, one namespace |
| `_customers` | customer list |
| `_index_{customerId}` | all languages with customer overrides applied |
| `_index_{customerId}/{namespace}` | as above, one namespace |
| `{languageKey}_{customerId}` | one language with customer overrides |
| `{languageKey}_{customerId}/{namespace}` | as above, one namespace |
| `_tag/{tag}/{languageKey}_{customerId}` | tag + customer combined |

Example payloads:

```jsonc
// GET /{projectToken}/_production/_index
{ "de": { "SALE": "Verkauf" }, "fr": { "SALE": "soldes" } }

// GET /{projectToken}/_production/de
{ "SALE": "Verkauf", "ADDRESS": "Adresse" }

// GET /{projectToken}/_production/_languages
[ { "key": "de", "name": "Deutsch", "isDefault": false, "icon": "de" } ]
```

The `icon` field is an ISO 3166-1 alpha-2 code usable with hosted flag icons.

Only one error is possible:

```json
{ "status": 404, "msg": "Hosting resource not found" }
```

A 404 usually means: never published, wrong environment key, wrong language key (they are
case-sensitive), or a customer/tag resource whose publishing option is switched off.

## Environments

| Environment | Key | Cache | Role |
|---|---|---|---|
| Latest | `_latest` | short | Testing; always the first publication target |
| Production | `_production` | long | What your users get |
| Custom | your choice | — | e.g. `staging`, created in Settings → Hosting |

Custom environments: unique key, **immutable after creation**, ordered in the settings list.
Publications cascade down that order, `_latest` always first. Deleting an environment removes its
resources from the dashboard; the underlying files linger at their URLs for a while.

Compare environments with the "*N* changed resources" button in the Hosting tab.

## Publishing

```bash
# CLI
simplelocalize publish --apiKey "$KEY" --environment _latest
simplelocalize publish --apiKey "$KEY" --environment _production

# API
curl -X POST 'https://api.simplelocalize.io/api/v2/environments/_latest/publish' \
  -H "X-SimpleLocalize-Token: $KEY"
```

- Paid plans only; 10 req/min per project; one publication at a time (concurrent requests error).
- Full publication always hits `_latest` first, then cascades.
- Selected keys can be published straight to any environment from the editor's right-click menu —
  the only way to reach a non-Latest environment without a full publication. Useful for hotfixes.
- `PUBLISH_AFTER_IMPORT` (import) and `AUTO_PUBLISH` (auto-translation) publish to `_latest`
  automatically.

Check what is live:

```bash
curl 'https://api.simplelocalize.io/api/v2/environments/_production' -H "X-SimpleLocalize-Token: $KEY"
```

## Pulling hosted files

```bash
simplelocalize pull --apiKey "$KEY" --pullPath ./hosting/ --environment _latest
simplelocalize pull --apiKey "$KEY" --pullPath ./hosting/ --environment _latest --filterRegex '_index.json'
```

Useful when you want the exact published artifacts (for a build, a diff, or a bundled fallback)
rather than a fresh export.

## Settings (Settings → Hosting)

Changes take effect only after the next publication.

- **Missing translations** — empty string, or omit the key entirely.
- **Fallback translations** — use the fallback chain from the Languages tab, or empty strings.
  Requires a default language.
- **JSON format** — nested (`{"en":{"key":"value"}}`) or flat (`{"en.key":"value"}`). Nested breaks
  when keys collide (`navigation` and `navigation.title` cannot coexist); flat is the safe choice.
- **Publication labels** — name publications for easier identification.
- **Tag-based publishing** — generates `_tags` and `_tag/...` resources.
- **Published resources** — toggles, e.g. hiding the public `_customers` list.
- **Custom environments** — create/order/delete.

## Custom hosting providers

Publish to your own AWS S3, Google Cloud Storage or Azure Blob Storage instead of the
SimpleLocalize CDN, for full control over delivery and retention. Configure in Settings → Hosting;
`PATCH /api/v1/hosting/custom-hosting` does it via API. Custom environments work with it too.

## Runtime fetch patterns

```javascript
const PROJECT_TOKEN = "5a5b...";      // safe to expose
const ENV = "_production";

async function loadTranslations(language) {
  const response = await fetch(`https://cdn.simplelocalize.io/${PROJECT_TOKEN}/${ENV}/${language}`);
  if (!response.ok) throw new Error(`translations ${language}: ${response.status}`);
  return response.json();
}
```

Practical notes:

- Point development at `_latest` and production builds at `_production`.
- `_production` is cached aggressively — a publication is not visible instantly. That is a feature;
  do not bust it with cache-busting query strings on every request.
- Fetch per language (or per language+namespace) rather than `_index` unless the app genuinely
  needs every language at once. `_index` grows with the project.
- Always keep a bundled fallback for the default language so a CDN failure degrades gracefully.
