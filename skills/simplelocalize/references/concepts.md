# Concepts

The domain model behind every CLI flag and API field.

## Project

The top-level container: keys, languages, translations, hosting environments, settings. Two
credentials identify it — the **API Key** (write access, keep secret) and the **project token**
(public, used in CDN URLs). Create projects via the Projects API with a Personal Token.

## Translation key

The identifier your code uses. A key is identified by **key text + namespace** — the same text in
two namespaces is two distinct keys.

Key metadata:

| Field | Meaning |
|---|---|
| `description` | Translator-facing note, editable in the editor |
| `codeDescription` | Context uploaded from the codebase; visible to translators, not editable by them |
| `tags` | Free-form labels |
| `charactersLimit` | Max length for translations (`-1` clears) |
| `lock` | Prevents edits |
| `deprecated` | Marked unused; kept for reference, can be reactivated |
| `lastSeenAt` / `lastSeenSource` | When the key last arrived from an import |

Deprecation is the soft alternative to deletion — see `DEPRECATE_NOT_PRESENT_KEYS` in `options.md`.

## Language

- **Language key**: up to 20 characters, letters/digits/`-`/`_`, **case-sensitive** (`en` ≠ `EN`).
  Used as the filename component in exports, in CDN URLs, in API filters, and in `{lang}`.
- **Language name**: display name only.

Conventions: ISO 639-1 (`en`, `de`, `fr`), ISO 3166-1 country codes, or a combination (`en_US`,
`pt-BR`). Pick one and hold to it — mixing `en` and `en_GB` in one project causes fallback confusion.

**Default language**: the auto-translation source, the hosting fallback, and the source language
shown in the editor. One per project.

**Fallback languages**: per-language chains (`es_MX` → `es` → default). Applied on export only with
`ENABLE_FALLBACKS`, and in hosting only when configured in the hosting settings.

**Flags**: derived from the language key via ISO 3166-1 alpha-2, case-insensitive. `zh_hans`/
`zh_hant` → Chinese; anything starting with `en` → GB. Overridable per language.

**Deleting a language deletes every translation in it.**

## Translation

One key + one language (+ optionally one customer) → one text. Attributes: `text`, `reviewStatus`
(`REVIEWED` / `NOT_REVIEWED`), `lastModifiedAt`.

## Namespace

Groups keys by feature, page or module (`common`, `checkout`, `emails`). Optional. Part of key
identity. Available as the `{ns}` path placeholder, an import/export filter, a CDN path segment,
and an editor filter.

Namespace or tag? Namespaces are hierarchical and structural — one per key, and they shape the file
layout. Tags are flat labels — many per key, and they cut across namespaces.

## Tag

Many-to-many labels on keys. Used for:

- filtering in the editor
- `--uploadTags` / `--downloadTags` (`_none` matches keys with no tags)
- **tag-based hosting** — separate CDN resources per tag (`mobile`, `web`, `email`), so a client
  fetches only the subset it needs
- translator permissions scoped to tags

A key with several tags appears in every one of those tag resources.

## Customer (Business plan)

An override layer for one client: a different translation for the same key and language, falling
back to the base translation when no override exists. Customer ID: max 40 chars,
letters/digits/`-`/`_`; 25 per project by default.

Reachable through `--uploadCustomerId`/`--downloadCustomerId`, the `{customer}` path placeholder,
the `customerId` API parameter, and CDN paths like `{languageKey}_{customerId}`. Project members
can be granted access to specific customer contexts only.

## Environment

A published snapshot of the translations. `_latest` and `_production` by default, plus custom ones.
See `translation-hosting.md`.

## Pluralization — ICU MessageFormat

Plurals are stored as **ICU MessageFormat** regardless of the source format, and converted back on
export. That is what lets one project feed Android, iOS and web at once.

```
{count, plural, one {Found one song} other {Found # songs}}
```

Android in, ICU stored, Apple out — no manual conversion.

Plural categories: `zero`, `one`, `two`, `few`, `many`, `other`. **`other` is mandatory** in every
ICU plural or select. Which categories a language uses is defined by CLDR (English: `one`/`other`;
Polish: `one`/`few`/`many`/`other`).

Selection on a non-numeric variable works the same way:

```
{gender, select, male {He is logged in} female {She is logged in} other {They are logged in}}
```

Syntax tester: https://simplelocalize.io/tools/icu-message-syntax-tester/

## Universal placeholders

Solves the cross-platform placeholder problem: Android writes `Hello %1$s, you have %2$d messages`,
Apple writes `Hello %1$@, you have %2$lld messages`. Same sentence, incompatible syntax.

Universal form sits in between:

```
Hello {%1$s}, you have {%2$i} new messages
```

| Type | Symbol | Example |
|---|---|---|
| String | `s` | `{%s}` |
| Integer | `i` | `{%i}` |
| Float | `f` | `{%f}`, `{%.2f}` |

Positional indexes (`{%1$s}`) and precision (`{%1$.2f}`) are supported.

Conversion table:

| Android | Apple | Universal |
|---|---|---|
| `%s` | `%@` | `{%s}` |
| `%d` | `%lld` / `%d` | `{%i}` |
| `%f` | `%f` | `{%f}` |
| `%1$s` | `%1$@` | `{%1$s}` |
| `%1$d` | `%1$lld` | `{%1$i}` |

Enable with the `UNIVERSAL_PLACEHOLDERS` option on **both** import and export. Currently supported
for `android-strings` and `localizable-xcstrings`. Works inside plural variants too.

Migrating an existing project: re-import the source files with `UNIVERSAL_PLACEHOLDERS` plus
`UPDATE_TRANSLATIONS`. Reversible — import again without the option to go back.

## Auto-translation

Providers: **OpenAI**, **Google Translate**, **DeepL**, **OpenRouter.ai**, or a custom/local AI
endpoint (`/v1/responses` preferred, `/v1/chat/completions` supported). Bring your own API key and
the work does not count against the plan quota.

Quality controls:

- **AI context** — project-level instructions (tone, domain), plus per-language context. DeepL has
  its own project-context field.
- **Glossary** — preferred term translations, fed to AI/DeepL providers, checked by QA, and used
  for Translation Memory perfect matches. Hints, not guarantees. With your own DeepL key,
  glossaries are pulled from your DeepL account and matched by language pair.
- **Variable exclusion** — text inside `{}` (configurable to `[]`, `<>`, `()`) is never translated.
  ICU messages are detected automatically: the literal parts are translated, the variables are not.
- **Excluded words** — a per-project list, always applied.
- **Apply perfect matches** — reuse exact Translation Memory hits before calling a provider.

Defaults to translating only empty strings. `FORCE_REPLACE` overwrites everything.

## Translation Memory

Stores previously translated segments and suggests them for similar text. Perfect matches can be
applied automatically before auto-translation, which saves quota and keeps repeated strings
consistent.

## Review status

`REVIEWED` / `NOT_REVIEWED` per translation. Any change marks a translation not accepted unless
`MARK_AS_ACCEPTED` is set on import. Export filters: `ONLY_ACCEPTED`, `ONLY_NEEDS_REVIEW`.

## Screenshots

Images attached to keys so translators can see the UI context. Uploadable as base64 or file via
`POST /api/v1/translation-keys/screenshots` (plus `/file-upload` and `/bulk` variants), and pushed
automatically by the Figma and Sketch plugins.
