# File formats

The same format string is used everywhere: CLI `--uploadFormat`/`--downloadFormat`, API
`uploadFormat`/`downloadFormat`, and the web import/export panel. An unrecognised value fails with
`Cannot find proper format for: <value>`.

> The OpenAPI spec's format enum is **incomplete** — it omits XLIFF, ARB, markdown, CSV, `xcloc`,
> `browser-extension-json` and others. The list below comes from the server's own `FileFormat`
> enum, cross-checked against the live `GET /api/v1/file-formats` endpoint (public, no auth
> needed), which is the quickest way to confirm what the server accepts today.

## All formats

34 values. "Multi-language" means one file carries several languages at once.

| Value | Format | Multi-language |
|---|---|---|
| `single-language-json` | JSON, one language per file | no |
| `multi-language-json` | JSON, all languages in one file | **yes** |
| `json` | generic JSON | no |
| `browser-extension-json` | `messages.json` for Chrome/Firefox/Edge/Safari extensions | no |
| `simplelocalize-json` | SimpleLocalize's own JSON, carries key metadata | no |
| `project-json` | versioned JSON: keys, all languages and key metadata in one file | **yes** |
| `excel` | `.xlsx` spreadsheet | **yes** |
| `csv-translations` | CSV with a `key` column + one column per language | **yes** |
| `tsv` | tab-separated equivalent of `csv-translations` | **yes** |
| `xliff:1.2` | XLIFF 1.2 | no |
| `xliff:2` | XLIFF 2.0 | no |
| `xcloc` | Xcode Localization Catalog (XLIFF 1.2 + `Contents.json`) | no |
| `translation-as-file` | one file per translation key (any extension) | no |
| `markdown` | one `.md` file per key (TAF specialised for Markdown) | no |
| `yaml` | YAML | no¹ |
| `ini` | INI file — **beta** | no |
| `java-properties` | `.properties` | no |
| `localizable-xcstrings` | Apple `.xcstrings` string catalog | **yes** |
| `localizable-strings` | Apple `Localizable.strings` (legacy) | no |
| `localizable-strings-dict` | Apple `.stringsdict` (plurals, device variants) | no |
| `android-strings` | Android `strings.xml` | no |
| `php-array` | PHP array file | no |
| `qt-linguist` | Qt Linguist `.ts` | no |
| `resx` | .NET `.resx` | no |
| `po-pot` | Gettext `.po` / `.pot` | no |
| `arb` | Flutter ARB | no |
| `module-exports` | CommonJS `module.exports = {...}` | no |
| `javascript` | JS/TS ES module export | no |

¹ `yaml` is single-language by default; the `MULTI_LANGUAGE` option makes one file hold several.

### Deprecated — still accepted, do not use in new work

| Value | Use instead |
|---|---|
| `csv` | `csv-translations` (`csv` is a bare key list with no translations) |
| `android` | `android-strings` |
| `android-xml` | `android-strings` |
| `string-resources` | `android-strings` |
| `ios` | `localizable-xcstrings` |
| `format-js-cli` | `simplelocalize-json` |

## Choosing one

| Stack | Format |
|---|---|
| i18next, react-i18next, next-i18next, vue-i18n, next-intl | `single-language-json` |
| FormatJS / react-intl (extracted output) | `simplelocalize-json` |
| Offline / mobile app loading everything at once | `multi-language-json` |
| Backup, migration between projects, import with descriptions/tags | `project-json` |
| Android | `android-strings` |
| iOS / macOS (modern) | `localizable-xcstrings` |
| iOS / macOS (legacy) | `localizable-strings` + `localizable-strings-dict` |
| Xcode round-trip via translators | `xcloc` |
| Flutter | `arb` |
| Java / Spring | `java-properties` |
| .NET | `resx` |
| Qt | `qt-linguist` |
| PHP (Laravel etc.) | `php-array` |
| Django, WordPress, C/C++ | `po-pot` |
| Ruby on Rails, generic config | `yaml` |
| Handing files to a translation agency | `xliff:1.2` / `xliff:2` |
| Non-technical reviewers | `excel` or `csv-translations` |
| Blog posts, docs, long-form content | `markdown` / `translation-as-file` |
| Browser extension | `browser-extension-json` |

## Format notes worth knowing

### `single-language-json` / `multi-language-json`

Nested JSON is flattened on the way in: `{"home":{"title":"Hi"}}` becomes the key `home.title`.
Export flat by default; add `WRITE_NESTED` to restore the nesting.

`WRITE_NESTED` **fails on colliding keys** — a project holding both `navigation` and
`navigation.title` cannot produce valid nested JSON. Either rename the keys or export flat.

```json
// multi-language-json
{ "en": { "home.title": "Hi" }, "pl": { "home.title": "Cześć" } }
```

### `simplelocalize-json`

The single-language format that round-trips key **metadata** (for every language in one file, use
`project-json`):

```json
{
  "say_hi": {
    "message": "Cześć!",
    "description": "Welcome message",
    "charactersLimit": 21,
    "tags": ["mobile"],
    "lock": true
  }
}
```

- `message` (or `defaultMessage` — FormatJS CLI output works as-is)
- `description`, `charactersLimit` (`-1` clears), `tags` (`[]` clears), `lock`
- Omitting a field leaves the existing value alone; to clear a description set it to `""`.
- Namespaced keys are exported prefixed (`namespace:key`) with explicit `key`/`namespace` fields,
  since JSON object keys must be unique.

This is also the format `simplelocalize extract` writes.

### `project-json`

Keys, translations in **all languages** and metadata (description, tags, character limit, lock,
attributes) in one versioned file. The best choice for backups, moving keys between projects, and
uploading source strings together with translator context. Namespace is a field, not a key prefix.

```json
{
  "version": 1,
  "keys": [
    { "key": "signup.button", "translations": { "en": { "text": "Sign up", "reviewStatus": "REVIEWED" }, "pl": "Zarejestruj się" } },
    { "key": "signup.email", "namespace": "common", "translations": { "en": "Email", "pl": "Adres e-mail" } }
  ]
}
```

A translation is either a plain string or an object with `text` and `reviewStatus`. Multi-language:
do not combine it with `--uploadLanguageKey` or a `{lang}` placeholder.

### `csv-translations`

Header row required: first column `key`, then one column per language. **Comma-separated only** —
other delimiters are not supported. Values may be wrapped in `"` or `'`; typographic quotes
(`“ ”`, `‘ ’`) break parsing.

Optional extra columns: `description` and `namespace`.

```csv
"key","english","polish","description","namespace"
"welcome","Welcome!","Witajcie","","home"
```

Descriptions uploaded via CLI become **code descriptions**; add `UPDATE_DESCRIPTIONS` to write
translator descriptions instead.

### `translation-as-file` and `markdown`

One file per key — for content that is not key-value shaped (blog posts, docs, legal text).
Requires CLI 2.8.0+. Uses a **third path placeholder**, `{translationKey}`:

```bash
simplelocalize upload --apiKey "$KEY" \
  --uploadFormat markdown \
  --uploadPath ./blog-posts/{lang}/{translationKey}

simplelocalize download --apiKey "$KEY" \
  --downloadFormat markdown \
  --downloadPath ./blog-posts/{translationKey}
```

`markdown` strips `.md` from the key on upload and re-adds it on download; `translation-as-file`
is the generic version and keeps whatever extension you give it. Via the web UI, upload a ZIP to
import many files at once — filename becomes the key, and all files must be in one language.

### `yaml`

Two options change its shape: `MULTI_LANGUAGE` (all languages in one file — YAML only) and
`LANGUAGES_NESTED` (language keys nested under translation keys rather than at the top).

### `excel`

`SHEETS_AS_NAMESPACES` maps sheets to namespaces in both directions. `INCLUDE_DESCRIPTIONS` adds a
description column on export.

### Android / Apple and pluralization

Plurals are converted to **ICU MessageFormat** on import and back to the native shape on export, so
the same key can serve Android and iOS. Placeholder syntax differs between platforms (`%1$s` vs
`%1$@`) — the `UNIVERSAL_PLACEHOLDERS` option normalises that. See `concepts.md`.

For Android's `values/` vs `values-de/` directory convention, use the CLI `mappings` block
(`cli.md`).
