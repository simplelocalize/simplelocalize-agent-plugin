# Options

Option flags customise import, export and auto-translation. Same names everywhere:

| Where | How |
|---|---|
| CLI | `--uploadOptions A,B` / `--downloadOptions A,B` / `--autoTranslateOptions A,B` |
| Config file | `uploadOptions:` / `downloadOptions:` list |
| API | `importOptions=` / `downloadOptions=` query params (repeatable) |
| Web UI | checkboxes in the Data tab import/export panels |
| GitHub App | `options:` list under a file entry |

## Import / upload options

| Option | Effect |
|---|---|
| `UPDATE_TRANSLATIONS` (alias `REPLACE_TRANSLATION_IF_FOUND`) | Update translations that already have text. **Without this, existing text is never overwritten** — only empty translations get filled. CLI shorthand: `--update`. |
| `DELETE_NOT_PRESENT_KEYS` | Delete every key absent from the file. **Destructive.** CLI shorthand: `--delete`. |
| `DEPRECATE_NOT_PRESENT_KEYS` | Mark absent keys deprecated instead of deleting them. The safe alternative. Scoped to the namespace if one is given. |
| `ACTIVATE_PRESENT_KEYS` | Clear the deprecated flag on keys present in the file. Pairs with the above to track what the codebase actually uses. |
| `PUBLISH_AFTER_IMPORT` | Publish to `_latest` right after the import. |
| `TRIM_LEADING_TRAILING_SPACES` | Strip surrounding whitespace from imported text. |
| `UNESCAPE_NEW_LINES` | Turn literal `\n` into real newlines. |
| `UNESCAPE_SINGLE_QUOTES` | Turn `''` into `'`. An odd trailing quote is left alone. |
| `UPDATE_ORDER` | Reorder keys to match the file. Slow on large files; unreliable for multi-file imports. |
| `UPDATE_DESCRIPTIONS` | Write **translator** descriptions instead of code descriptions (the CLI default). |
| `MARK_AS_ACCEPTED` | Mark every imported translation accepted, changed or not. |
| `MARK_AS_NEEDS_REVIEW` | Mark every imported translation not accepted, changed or not. |
| `SHEETS_AS_NAMESPACES` | Excel: read each sheet as a namespace. |
| `UNIVERSAL_PLACEHOLDERS` | Convert native format specifiers to universal placeholders. See `concepts.md`. |
| `MULTI_LANGUAGE` | YAML only: the file holds several languages. |
| `LANGUAGES_NESTED` | Language keys are nested under translation keys, not at the top level. |

The safe "keep the platform in sync with the codebase" combination:

```
UPDATE_TRANSLATIONS,DEPRECATE_NOT_PRESENT_KEYS,ACTIVATE_PRESENT_KEYS
```

Prefer it over `DELETE_NOT_PRESENT_KEYS`, which throws away translation work permanently.

## Export / download options

### Content selection

| Option | Effect |
|---|---|
| `ONLY_TRANSLATED` | Only keys with non-empty text |
| `ONLY_NOT_TRANSLATED` | Only keys with empty text |
| `ONLY_ACCEPTED` | Only accepted translations |
| `ONLY_NEEDS_REVIEW` | Only translations flagged for review |
| `EXCLUDE_DEPRECATED_KEYS` | Skip deprecated keys |
| `ENABLE_FALLBACKS` | Fill missing translations from the fallback chain (was `DEFAULT_IF_MISSING`). Needs a default language. |

For multi-language formats, the `ONLY_*` filters keep a key if **any** language matches.

### Structure

| Option | Effect |
|---|---|
| `WRITE_NESTED` | Split flat keys into nested objects on `.`. Fails on colliding keys (`navigation` + `navigation.title`). |
| `SPLIT_BY_NAMESPACES` | One file per namespace |
| `SPLIT_BY_LANGUAGES` | One file per language |
| `MULTI_LANGUAGE` | YAML only: everything in one file |
| `LANGUAGES_NESTED` | Nest language keys under translation keys |
| `SHEETS_AS_NAMESPACES` | Excel: one sheet per namespace |
| `ZIP_FILES` | Deliver the export as a single archive |

### Metadata columns

`INCLUDE_DESCRIPTIONS` (translator descriptions by default; add `USE_CODE_DESCRIPTIONS` for code
descriptions instead), `INCLUDE_TAGS`, `INCLUDE_CHARACTERS_LIMIT`, `INCLUDE_LOCK_STATE`.

### Text escaping

| Option | Effect |
|---|---|
| `ESCAPE_SINGLE_QUOTES` | `'` → `''` |
| `ESCAPE_NEW_LINES` | real newlines → `\n` (mainly for CSV) |
| `UNIVERSAL_PLACEHOLDERS` | Convert universal placeholders back to the target platform's native specifiers |

## Auto-translation options

| Option | Effect |
|---|---|
| `FORCE_REPLACE` | Retranslate everything, including existing translations. **Consumes quota and overwrites human work.** CLI shorthand: `--force`. |
| `USE_TRANSLATION_KEYS` | Fall back to the key itself as source text when no translation exists. `MY_TRANSLATION_KEY` → `My translation key` (underscores/dashes → spaces, trimmed, capitalised). |
| `AUTO_PUBLISH` | Publish to `_latest` after a successful job. |

Default behaviour translates only empty strings.

## Sort orders

CLI `--downloadSort`, API `sort`:

`LEXICOGRAPHICAL` (CLI) / `DEFAULT` (API), `NEWEST_KEYS_FIRST`, `NEWEST_KEYS_LAST`, `NAMESPACES`,
`IMPORT_ORDER`.

## Gotchas

- Options are **case-sensitive** and must be exact.
- `UNIVERSAL_PLACEHOLDERS` only works when set on **both** import and export. One-sided use leaves
  placeholders in the wrong syntax.
- `MULTI_LANGUAGE` and `LANGUAGES_NESTED` are documented for YAML; they are ignored elsewhere.
- `UPDATE_ORDER` on a multi-file import will not do what you expect.
- CLI shorthands map exactly: `--update` → `UPDATE_TRANSLATIONS`, `--delete` →
  `DELETE_NOT_PRESENT_KEYS`, `--force` → `FORCE_REPLACE`.
