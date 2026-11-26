# Recipes

End-to-end workflows. Each assumes `SIMPLELOCALIZE_API_KEY` is exported.

## 1. Onboard an existing codebase

You have `./locales/{en,de,fr}.json` and an empty project.

```bash
# 1. import everything that already exists, so no translation work is lost
for lang in en de fr; do
  simplelocalize upload \
    --apiKey "$SIMPLELOCALIZE_API_KEY" \
    --uploadPath ./locales/$lang.json \
    --uploadFormat single-language-json \
    --uploadLanguageKey $lang \
    --uploadOptions UPDATE_TRANSLATIONS
done

# 2. verify
simplelocalize status --apiKey "$SIMPLELOCALIZE_API_KEY"

# 3. write a config so later runs are one word
simplelocalize init
```

Then set the default language in the Languages tab (or with the MCP `update_language` tool,
`isDefault: true`) — auto-translation and hosting fallbacks depend on it.

This is the one time it is right to upload every language. From here on, push only the source
language.

Check the key count against the source file before trusting the import:

```bash
python3 -c "import json;print(len(json.load(open('./locales/en.json'))))"
```

A large mismatch usually means the wrong format, or nested JSON being flattened (expected — see
`file-formats.md`).

## 2. Daily developer loop

`simplelocalize.yml`:

```yaml
# no apiKey: export SIMPLELOCALIZE_API_KEY instead
uploadPath: ./locales/en.json
uploadLanguageKey: en
uploadFormat: single-language-json
uploadOptions:
  - UPDATE_TRANSLATIONS
downloadPath: ./locales/{lang}.json
downloadFormat: single-language-json
```

```bash
simplelocalize upload      # after adding strings
simplelocalize download    # before building
```

Dry-run first when a path pattern is new:

```bash
simplelocalize upload --dryRun     # which files would be sent
simplelocalize upload --preview    # what would change on the platform
```

## 3. CI pipeline: push source, translate, ship

```yaml
- name: Upload source strings
  run: |
    simplelocalize upload \
      --apiKey "$SIMPLELOCALIZE_API_KEY" \
      --uploadPath ./locales/en.json \
      --uploadFormat single-language-json \
      --uploadLanguageKey en \
      --uploadOptions UPDATE_TRANSLATIONS,ACTIVATE_PRESENT_KEYS,DEPRECATE_NOT_PRESENT_KEYS

- name: Fill gaps
  run: simplelocalize auto-translate --apiKey "$SIMPLELOCALIZE_API_KEY"

- name: Pull translations
  run: |
    simplelocalize download \
      --apiKey "$SIMPLELOCALIZE_API_KEY" \
      --downloadPath ./locales/{lang}.json \
      --downloadFormat single-language-json \
      --downloadOptions EXCLUDE_DEPRECATED_KEYS
```

Then either commit the result or open a PR. Prefer the GitHub App if you are on GitHub — it does
all of this without a workflow file (`automation.md`).

`auto-translate` is asynchronous: a download in the same step can race it. Poll
`GET /api/v2/jobs` until nothing is `STARTED`, or move the download to a later job.

## 4. Add a language

```bash
curl -X POST 'https://api.simplelocalize.io/api/v1/languages' \
  -H "X-SimpleLocalize-Token: $SIMPLELOCALIZE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"key":"it","name":"Italian"}'

simplelocalize auto-translate --apiKey "$SIMPLELOCALIZE_API_KEY" --languageKeys it
simplelocalize publish        --apiKey "$SIMPLELOCALIZE_API_KEY" --environment _latest
```

Review the machine output before publishing to `_production`. Deleting a language deletes its
translations, so double-check the key before any cleanup.

## 5. Ship translations without redeploying

```bash
simplelocalize publish --apiKey "$SIMPLELOCALIZE_API_KEY" --environment _latest
# verify in a staging build, then:
simplelocalize publish --apiKey "$SIMPLELOCALIZE_API_KEY" --environment _production
```

App side:

```javascript
const ENV = import.meta.env.PROD ? "_production" : "_latest";
const url = `https://cdn.simplelocalize.io/${PROJECT_TOKEN}/${ENV}/${locale}`;
```

`_production` is cached hard — a publish is not visible instantly, by design. Keep the default
language bundled so a CDN failure is survivable.

## 6. One project, Android + iOS

```bash
# Android source in
simplelocalize upload --apiKey "$KEY" \
  --uploadFormat android-strings \
  --uploadPath ./android/app/src/main/res/values/strings.xml \
  --uploadLanguageKey en \
  --uploadOptions UNIVERSAL_PLACEHOLDERS

# both platforms out
simplelocalize download --apiKey "$KEY" \
  --downloadFormat android-strings \
  --downloadPath ./android/app/src/main/res/values-{lang}/strings.xml \
  --downloadOptions UNIVERSAL_PLACEHOLDERS

simplelocalize download --apiKey "$KEY" \
  --downloadFormat localizable-xcstrings \
  --downloadPath ./ios/Localizable.xcstrings \
  --downloadOptions UNIVERSAL_PLACEHOLDERS
```

`UNIVERSAL_PLACEHOLDERS` on **both** sides normalises `%1$s` ↔ `%1$@` ↔ `{%1$s}`. Plurals ride
along as ICU. Add the `mappings` block for Android's `values/` directory (`cli.md`).

## 7. Keep the platform in sync with the codebase

Deleting keys is unrecoverable; deprecating is not.

```bash
simplelocalize upload \
  --apiKey "$SIMPLELOCALIZE_API_KEY" \
  --uploadPath ./locales/en.json \
  --uploadFormat single-language-json \
  --uploadLanguageKey en \
  --uploadOptions UPDATE_TRANSLATIONS,DEPRECATE_NOT_PRESENT_KEYS,ACTIVATE_PRESENT_KEYS
```

Keys missing from the file are flagged deprecated; keys that come back are reactivated. Exclude
them from exports with `EXCLUDE_DEPRECATED_KEYS`, and delete for real only after a few releases of
confidence.

## 8. Find untranslated strings

```bash
curl -G 'https://api.simplelocalize.io/api/v2/translations' \
  -H "X-SimpleLocalize-Token: $SIMPLELOCALIZE_API_KEY" \
  --data-urlencode 'language=de' \
  --data-urlencode 'textStatus=EMPTY' \
  --data-urlencode 'size=500'
```

Or as a file:

```bash
simplelocalize download --apiKey "$KEY" \
  --downloadPath ./missing.csv \
  --downloadFormat csv-translations \
  --downloadOptions ONLY_NOT_TRANSLATED
```

`simplelocalize status` gives per-language coverage at a glance.

## 9. Hand work to a translation agency

```bash
simplelocalize download --apiKey "$KEY" \
  --downloadPath ./handoff/{lang}.xliff \
  --downloadFormat xliff:1.2 \
  --downloadLanguageKeys de,fr \
  --downloadOptions ONLY_NOT_TRANSLATED,INCLUDE_DESCRIPTIONS

# ...and back
simplelocalize upload --apiKey "$KEY" \
  --uploadPath ./handoff/de.xliff \
  --uploadFormat xliff:1.2 \
  --uploadLanguageKey de \
  --uploadOptions UPDATE_TRANSLATIONS,MARK_AS_NEEDS_REVIEW
```

For non-technical reviewers swap XLIFF for `excel` or `csv-translations`.

## 10. Migrate from another platform

1. Export from the old tool in the most faithful format it offers (XLIFF preserves the most;
   `multi-language-json` and `csv-translations` are easy).
2. Import the **source language first**, confirm the key count, then the rest.
3. Recreate structure: namespaces (`--uploadNamespace` or `{ns}`) and tags (`--uploadTags`).
4. Set the default language and fallback chains.
5. Spot-check plurals — they become ICU (`concepts.md`), which is usually right but worth verifying
   for languages with `few`/`many`.
6. Publish to `_latest`, compare against the old output, then `_production`.

Do not use `DELETE_NOT_PRESENT_KEYS` during a migration. A partial export plus that option empties
the project.

## 11. Content files (blog posts, docs)

```bash
simplelocalize upload --apiKey "$KEY" \
  --uploadFormat markdown \
  --uploadPath ./content/en/{translationKey}

simplelocalize download --apiKey "$KEY" \
  --downloadFormat markdown \
  --downloadPath ./content/{lang}/{translationKey}
```

Each file becomes one translation key (`.md` stripped on the way in, restored on the way out). Use
`translation-as-file` for other extensions. Requires CLI 2.8.0+.

## 12. Recover from a bad import

- **Overwrote good translations** — restore from the Hosting environment: an earlier publication
  still holds the previous text (`pull --environment _production`), and hosting rollbacks can push
  a previous publication back to `_latest`. Project backups are the other route.
- **Created keys in the wrong namespace** — bulk-delete them by key+namespace
  (`DELETE /api/v1/translation-keys/bulk`), then re-upload with `--uploadNamespace`.
- **Wrong language key** — the language now exists with the wrong key. Re-upload under the right
  key, verify, then delete the wrong language (which deletes its translations).

Prevention costs nothing: `--dryRun` and `--preview` before any unfamiliar import.
