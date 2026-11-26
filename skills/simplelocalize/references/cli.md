# SimpleLocalize CLI

Official command-line tool. Java + Picocli, shipped as a **native binary** (GraalVM), so there is
no JVM requirement in the normal case. Repo: https://github.com/simplelocalize/simplelocalize-cli

Flags below are taken from the CLI sources (v2.12.0) and are authoritative — several have short
aliases the docs site does not mention.

## Install

```bash
# macOS / Linux / Windows (WSL)
curl -s https://get.simplelocalize.io/2.12/install | bash

# Windows (PowerShell)
. { iwr -useb https://get.simplelocalize.io/2.12/install-windows } | iex;

# npm wrapper (downloads the right native binary into node_modules/.bin)
npm install @simplelocalize/cli
```

Supports macOS (Apple Silicon + Intel), Linux (x86 + ARM64), Windows.

## Invocation

```
simplelocalize [-c <config.yml>] [--debug] <command> [flags]
```

Global flags: `-c` / `--config` (default `simplelocalize.yml`), `--debug`, `--help`, `--version`.

Flags always override values from the configuration file.

## Log in (CLI 2.13+)

```bash
simplelocalize login                                   # browser device flow
simplelocalize logout                                  # remove the stored key
simplelocalize logout --projectToken <projectToken>    # when several are stored
```

`login` prints a URL and a code; the user opens the URL, approves the CLI in SimpleLocalize and
picks a project. The project's API key is then stored in `~/.simplelocalize/credentials.json`
(mode 600), one entry per project, so it never has to be exported or written into the repository.
It waits for the user in the browser — an agent should ask the user to run it, not run it itself.

Where the API key comes from, first match wins:

1. `--apiKey`
2. `apiKey` in `simplelocalize.yml`
3. `SIMPLELOCALIZE_API_KEY`
4. the stored login — the one for `projectToken` in `simplelocalize.yml`, which is required when
   more than one login is stored

CI keeps using a secret in `SIMPLELOCALIZE_API_KEY`; `login` is for developer machines.

## Commands at a glance

| Command | Purpose |
|---|---|
| `upload` | Send local files to the Translation Editor |
| `download` | Write translations from the editor to local files |
| `auto-translate` | Machine-translate missing strings |
| `publish` | Push editor state to a hosting environment |
| `pull` | Download raw hosted resources from a hosting environment |
| `extract` | Scan source code for translation keys |
| `status` | Print project details |
| `init` | Write a sample `simplelocalize.yml` |
| `login` / `logout` | Store or remove a project API key on this machine (2.13+) |
| `purge` | **Destructive** — wipe all keys, translations, languages |

Every command except `init`/`extract`/`login`/`logout` accepts `--apiKey` and `--baseUrl` (custom server URL).

## `upload`

```bash
simplelocalize upload \
  --apiKey "$SIMPLELOCALIZE_API_KEY" \
  --uploadPath ./locales/en.json \
  --uploadFormat single-language-json \
  --uploadLanguageKey en
```

| Flag | Aliases | Notes |
|---|---|---|
| `--uploadPath` | `--path` | File(s) to upload; supports `{lang}` and `{ns}` placeholders |
| `--uploadFormat` | `--format` | See `file-formats.md` |
| `--uploadLanguageKey` | `--languageKey` | Language for the file; **cannot** combine with `{lang}` in the path |
| `--uploadNamespace` | `--namespace` | Namespace for the file; **cannot** combine with `{ns}` in the path |
| `--uploadOptions` | `--options` | Comma-separated, see `options.md` |
| `--uploadTags` | `--tags` | Comma-separated; `_none` clears tags |
| `--uploadCustomerId` | `--customerId` | Business plan |
| `--update` | `--overwrite`, `--replace` | Shorthand for `UPDATE_TRANSLATIONS` |
| `--delete` | — | Shorthand for `DELETE_NOT_PRESENT_KEYS` — **destructive** |
| `--dryRun` | — | List files that would be uploaded; uploads nothing |
| `--preview` | — | Show the changes the import would make, without applying them |

**Default behaviour**: new keys are created and *empty* translations are filled. Existing text is
left alone unless `--update` is passed.

Placeholders in `--uploadPath` work in directory or file position:

```
--uploadPath ./locales/messages.json            # one file
--uploadPath ./locales/{ns}/messages_en.json    # every namespace, one language
--uploadPath ./{lang}/index.json                # every language (discouraged)
```

Uploading every language on every run is wasteful — push only the source language and let the
platform own the rest.

## `download`

```bash
simplelocalize download \
  --apiKey "$SIMPLELOCALIZE_API_KEY" \
  --downloadPath ./locales/{lang}.json \
  --downloadFormat single-language-json \
  --downloadLanguageKeys en,de,fr
```

| Flag | Aliases | Notes |
|---|---|---|
| `--downloadPath` | `--path` | Supports `{lang}`, `{ns}`, `{customer}` |
| `--downloadFormat` | `--format` | See `file-formats.md` |
| `--downloadLanguageKeys` | `--downloadLanguageKey`, `--languageKey`, `--languageKeys` | Comma-separated filter |
| `--downloadOptions` | `--options` | Comma-separated, see `options.md` |
| `--downloadTags` | `--tags` | `_none` matches keys with no tags |
| `--downloadSort` | `--sort` | `LEXICOGRAPHICAL`, `NEWEST_KEYS_FIRST`, `NEWEST_KEYS_LAST`, `NAMESPACES`, `IMPORT_ORDER` |
| `--downloadNamespace` | `--namespace` | Single-namespace filter |
| `--downloadCustomerId` | `--customerId` | Business plan |

`download` reads the **editor** state, not the CDN. Use `pull` for hosted resources.

## `auto-translate`

```bash
simplelocalize auto-translate --apiKey "$KEY" --languageKeys fr,pl
simplelocalize auto-translate --apiKey "$KEY" --languageKeys fr,pl --force
```

| Flag | Aliases | Notes |
|---|---|---|
| `--autoTranslateLanguageKey` | `--languageKey`, `--languageKeys` | Comma-separated; omit for all languages |
| `--autoTranslateOptions` | `--options` | `FORCE_REPLACE`, `USE_TRANSLATION_KEYS`, `AUTO_PUBLISH` |
| `--force` | — | Shorthand for `FORCE_REPLACE` — retranslates everything and **consumes quota** |

Only untranslated strings are processed by default. `--force` overwrites human translations too;
confirm with the user before using it.

## `publish` and `pull` (Translation Hosting)

```bash
simplelocalize publish --apiKey "$KEY" --environment _latest
simplelocalize publish --apiKey "$KEY" --environment _production

simplelocalize pull --apiKey "$KEY" --pullPath ./hosting/ --environment _latest
simplelocalize pull --apiKey "$KEY" --pullPath ./hosting/ --environment _latest --filterRegex '_index.json'
```

- `publish --environment` — target environment key. Publishing to `_production` is always preceded
  by a publish to `_latest`.
- `pull --pullPath` — output directory; `--filterRegex` narrows which resources are fetched.

Rate limit: 10 publications per minute per project. Do not publish inside a loop.

## `extract`

Scans local sources for translation keys and writes `extraction.json` (upload it with the
`simplelocalize-json` format).

```bash
simplelocalize extract --projectType yahoo/react-intl --searchDir ./src
simplelocalize upload --apiKey "$KEY" --uploadPath ./extraction.json --uploadFormat simplelocalize-json
```

| Flag | Notes |
|---|---|
| `--projectType` | Extractor to use (below) |
| `--searchDir` | Where to search, default `./` |
| `--output` | Output file, default `./extraction.json` |

Supported `--projectType` values:

| Library | Value |
|---|---|
| react-intl | `yahoo/react-intl` |
| Android (standard i18n) | `google/android` |
| iOS / macOS (standard i18n) | `apple/ios-macos` |
| react-i18next | `i18next/i18next` |
| EJS | `mde/ejs` |
| `data-i18n-key` attributes (HTML) | `simplelocalize/data-i18n-key` |

## `status`, `init`, `purge`

```bash
simplelocalize status --apiKey "$KEY"     # project details
simplelocalize init                       # write a sample simplelocalize.yml
simplelocalize purge --apiKey "$KEY"      # DESTRUCTIVE, asks for confirmation
```

`purge --force` skips the confirmation prompt. Treat it as unrecoverable data loss: get explicit
user approval, and never add `--force` yourself.

## Configuration file

Default `simplelocalize.yml` in the working directory; `-c path.yml` to point elsewhere. A
ready-to-edit template lives in `assets/simplelocalize.yml`.

```yaml
apiKey: API_KEY                 # or leave out and use SIMPLELOCALIZE_API_KEY / a stored login
projectToken: PROJECT_TOKEN     # 2.13+: picks the stored login; public, safe to commit

# upload
uploadPath: ./source-translations/messages_en.json
uploadLanguageKey: en-GB
uploadFormat: single-language-json
uploadTags:
  - development
uploadOptions:
  - UPDATE_TRANSLATIONS

# download
downloadPath: ./output-translations/messages_{lang}.json
downloadLanguageKeys: ['de-DE', 'fr-FR', 'pl-PL']
downloadFormat: single-language-json
downloadOptions:
  - WRITE_NESTED

# extract
searchDir: ./src
projectType: yahoo/react-intl
ignoreKeys:
  - WELCOME

# hosting
pullPath: ./src/hosting/
environment: '_production'
```

### Language mappings (CLI 2.11+)

Maps a SimpleLocalize language key onto a different `{lang}` value on disk — the standard fix for
Android, where the default locale lives in `values/` rather than `values-en/`:

```yaml
mappings:
  lang:
    - languageKey: "en"
      placeholder: ""       # 'en' -> {lang} = ''      -> ./res/values/strings.xml
    - languageKey: "de"
      placeholder: "-de"    # 'de' -> {lang} = '-de'   -> ./res/values-de/strings.xml
```

The mapping applies in both directions: `{lang}` → language key on upload, language key → `{lang}`
on download.

## CI/CD

Works with any runner — install the binary, then call it:

```bash
curl -s https://get.simplelocalize.io/2.12/install | bash
simplelocalize upload --apiKey "$SIMPLELOCALIZE_API_KEY" ...
```

For GitHub specifically, prefer the official action or the GitHub App — see `automation.md`.
Pin the CLI version (`.../2.12/install`) so a pipeline cannot drift onto a new major.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `simplelocalize: command not found` | Binary not on `PATH`. Download from GitHub releases, `chmod +x`, add to `PATH`, or run it directly. |
| `version 'GLIBC_2.33' not found` | Old glibc. Run the JAR instead: install Java 11+, then `java -jar simplelocalize-cli.jar <command>`. |
| Segmentation fault | Report as a GitHub issue; meanwhile fall back to `java -jar simplelocalize-cli.jar`. |
| `Cannot find proper format for: X` | Bad format string — check `file-formats.md`. |
| Keys imported with empty text | Missing `--uploadLanguageKey` (or `{lang}` in the path). |
| Existing translations unchanged after upload | Expected; add `--update`. |
| `429 Too Many Requests` | Back off, double the delay, retry. |

Add `--debug` for verbose output before filing anything.
