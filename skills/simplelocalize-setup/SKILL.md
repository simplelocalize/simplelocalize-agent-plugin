---
name: simplelocalize-setup
description: Set up SimpleLocalize in a codebase end to end — detect the framework and i18n library, find existing translation files, connect or create the SimpleLocalize project and its languages, import what exists, write simplelocalize.yml and sync scripts, wire translations into the app (local files or the Translation Hosting CDN), then auto-translate and verify. Use this whenever someone wants to add, integrate, connect, onboard or configure SimpleLocalize in a repository, or pastes a setup prompt from the SimpleLocalize dashboard with a project token — even if they only say "set up translations", "localize this app with SimpleLocalize" or "connect this repo to my SimpleLocalize project".
---

# Set up SimpleLocalize in a codebase

The goal is a repository where translations round-trip without manual steps: source strings go up
to SimpleLocalize, translations come back down (or are served from the CDN), and the developer
knows the one or two commands they will use from now on.

This skill is the procedure. The facts it relies on live in the companion `simplelocalize` skill;
read those files when a step points to them rather than guessing a flag or format name:

| File | Read it for |
|---|---|
| `../simplelocalize/references/integrations.md` | library → format table, file sync vs runtime fetch, per-library wiring |
| `../simplelocalize/references/file-formats.md` | exact format values, multi-language formats, per-format gotchas |
| `../simplelocalize/references/cli.md` | `simplelocalize.yml`, `{lang}`/`{ns}` placeholders, language `mappings`, CI |
| `../simplelocalize/references/translation-hosting.md` | CDN URLs, environments, publishing |
| `../simplelocalize/references/automation.md` | GitHub App, GitHub Action, other CI |
| `../simplelocalize/assets/simplelocalize.yml` | annotated config template |

## How to work

Do the read-only investigation first, then show the user one short plan and get a single
confirmation before changing anything in their project or their SimpleLocalize account. One
checkpoint is enough: asking at every step makes the setup feel slower than doing it by hand,
while asking at none risks importing the wrong files into a real project.

Some actions still need their own explicit yes, because they are hard to undo or cost money:
replacing existing translations, auto-translation (it uses the plan's character quota), publishing
to `_production`, deleting or moving files, and adding a new dependency (an i18n library, an
over-the-air SDK). A request in the user's own message for that action already is that yes —
"auto-translate the missing languages" in a setup prompt means do it, for the languages it names —
so do not ask again; anything beyond what they asked (other languages, `_production`, replace
options) still needs one. A goal is not a request for a particular way to reach it: "we want to fix
typos without a store release" tells you which option to propose, not that the user agreed to the
new dependency it brings.

If you cannot ask (a non-interactive run), take the most conservative path: do everything that
is local and reversible, do the listed actions only where the user's message asked for them, and
list the rest as next steps.

## Step 1 — Survey the repository (read-only)

Find out, and keep notes for the plan:

1. **Stack and i18n library** — `package.json`, `build.gradle`, `Podfile`/`*.xcodeproj`,
   `pubspec.yaml`, `pom.xml`, `*.csproj`, `requirements.txt`, and the imports in the code.
2. **Translation files** — where they are and how they are split:
   - one file per language (`locales/en.json`) → `{lang}` in the path;
   - one folder per language with several files (`locales/en/common.json`) → `{lang}` and
     `{ns}`; each file name becomes a namespace;
   - one file holding every language (`.xcstrings`, Excel, multi-language JSON) → a
     multi-language format, no `{lang}`.
3. **Language keys exactly as they appear on disk** — `en`, `en-US`, `pt_BR`, Android
   `values-pl`. SimpleLocalize language keys are case-sensitive and must match the `{lang}` value
   (or be mapped, see Step 5).
4. **Source language** — the one developers write first. Usually the most complete file, or the
   library's `defaultLocale` / `fallbackLng` / Android `values/`.
5. **Format** — from the library → format table in `integrations.md`. Confirm the exact value in
   `file-formats.md`.
6. **Size** — key count of the source file (flattened, for nested JSON) so the import can be
   verified later.

Which situation you are in decides the rest:

| Situation | Path |
|---|---|
| Translation files exist | Import them (Step 4), then config and wiring. The common case. |
| i18n library configured, few or no strings yet | Create languages, write config, add a sample key to prove the loop. |
| No i18n at all, text hardcoded in components | Propose a library that fits the stack and ask before installing. Set up the plumbing and convert **one** screen or component as a worked example; converting the whole app is a separate, larger task the user should choose to start. |

## Step 2 — Check what you have access to

- **SimpleLocalize MCP tools** (`get_setup_status`, `import_translations`, …): preferred for
  setting up the project — no API key in the shell, and every call is scoped to what the user
  granted.
- **CLI** (`simplelocalize --version`): needed for the ongoing sync, and for imports too many or
  too large to pass through MCP (see Step 4). Install instructions are in `cli.md`; for Node
  projects prefer the `@simplelocalize/cli` dev dependency so teammates and CI get the same version.
- **CLI credentials**: the CLI reads `SIMPLELOCALIZE_API_KEY` from the environment, or the key a
  `simplelocalize login` stored for this project (CLI 2.13+). If the variable is missing, prefer
  asking the user to run `simplelocalize login` themselves: it prints a URL and a code, they
  approve it in SimpleLocalize and pick the project, and the key is stored outside the repository.
  Do not try to complete it yourself — it waits for the user in a browser. For CI or an older CLI,
  tell them where to get the key (project → Settings → Credentials → API Key) and to export it
  themselves. If they paste it into the chat anyway, you may use it for this session, but do not
  write it into any file.

With neither MCP nor an API key you can still do all the local work (config, scripts, wiring); say
clearly that the import is the one step left for the user.

## Step 3 — Project and languages

**Project.** If the user gave a project token (dashboard prompts include it), use that project.
Otherwise call `list_projects` and ask which one. Then call `get_setup_status`: it shows which
setup steps are already done (keys imported, languages, default language, translations, app
connected, automation, team) and the details the later steps need — default language, languages,
namespaces and the CDN URL of each environment. `get_project` adds the key count.

Create a project with `create_project` only when the user wants a new one. The connection then
includes more than one project, so pass `projectToken` on every call.

If the project already has keys, it is not a fresh setup: say so and confirm before importing,
because imports into a live project change what translators and apps see.

**Languages.** Create each missing language with `create_language`, using the exact key from
disk (or the mapped key, Step 5). Do not rename or delete existing project languages without
asking — other apps may depend on them.

Then make the source language the project's **default language** with `update_language`
(`isDefault: true`), if it is not already. Auto-translation translates from it and the CDN falls
back to it, so set it before Step 7 rather than leaving it to the user. If the project already has
a different default language, ask before changing it — other apps may rely on that fallback.

## Step 4 — Import what already exists

Import the source language first, then the other languages, so the key set is defined by the
source and the other files only fill in translations.

**MCP `import_translations`** — takes every current file format, so use it when the files are
small. File content passes through the conversation, so for more than ~20 files or anything over a
few hundred KB, use the CLI instead.

- single-language formats: pass `languageKey`; for folder-per-language layouts pass `namespace`
  (the file name without extension);
- multi-language formats: no `languageKey`;
- binary formats (Excel, `xcloc`): `contentBase64`.

**CLI `upload`** — use it for many or large files, or when MCP is not available. The
`{lang}`/`{ns}` placeholders let one command upload every file.

In a fresh project, leave the replace options off (`REPLACE_TRANSLATION_IF_FOUND` in MCP,
`UPDATE_TRANSLATIONS` on a one-off CLI upload of target languages): there is nothing to replace,
and in a non-empty project they overwrite translators' work. Ask first if the project has keys.

**Verify** with `get_project` (or `simplelocalize status`): the key count should match the source
file. A large mismatch usually means the wrong format or an unexpected nesting/namespace split —
check `file-formats.md` before importing anything else.

## Step 5 — Write the sync configuration

Create `simplelocalize.yml` from `../simplelocalize/assets/simplelocalize.yml`, keeping only the
keys this project uses:

```yaml
# no apiKey here: the CLI reads SIMPLELOCALIZE_API_KEY or a stored `simplelocalize login`
projectToken: <projectToken>            # public; selects the stored login for this project
uploadPath: ./messages/en.json          # source language only
uploadLanguageKey: en
uploadFormat: single-language-json
uploadOptions:
  - UPDATE_TRANSLATIONS                 # the code is the source of truth for source-language text

downloadPath: ./messages/{lang}.json
downloadFormat: single-language-json
```

- **Upload only the source language** from now on. The other languages are edited in
  SimpleLocalize; uploading them on every run would overwrite translators' changes with stale
  copies from the repo. `UPDATE_TRANSLATIONS` is right for the source upload because the
  developer changing a string in code means the text changed.
- Always write `projectToken`. It is public and safe to commit, and it tells the CLI which
  stored login to use — without it, a developer logged in to several projects gets an error.
- Use `{lang}` and `{ns}` to match the layout found in Step 1.
- When disk names differ from language keys — Android `values/` for the default locale is the
  classic case — add `mappings` (see `cli.md`) instead of renaming languages or folders.
- Keep `downloadOptions` that the existing files need, e.g. `WRITE_NESTED` if the source JSON is
  nested — otherwise the first download rewrites every file flat and the diff is unreadable.

Then make it easy to run and safe to commit:

- add `SIMPLELOCALIZE_API_KEY=` to `.env.example` (create it if needed; CI and anyone not using
  `simplelocalize login` need it) and make sure the real `.env` is in `.gitignore`;
- Node projects: add `"i18n:upload": "simplelocalize upload"` and
  `"i18n:download": "simplelocalize download"` to `package.json` scripts; other stacks: a short
  README section with the two commands is enough.

## Step 6 — Wire translations into the app

Two models (details and code in `integrations.md`); ask which one if the user has not said:

- **File sync (default)** — the app keeps loading local files; `simplelocalize download` updates
  them. Usually no app code changes at all when files already exist.
- **Runtime fetch from the CDN** — translations update without a redeploy. Take the URL of each
  environment from `get_setup_status` (`cdnUrls`) rather than building it by hand; the shape is
  `https://cdn.simplelocalize.io/{projectToken}/{environment}/{language}` (append `/{namespace}`
  for namespaced projects — check `translation-hosting.md`). Use `_latest` in development and
  `_production` in production, and keep bundled source-language files as a fallback so the app
  still renders if the CDN is unreachable. The project token is public and safe in client code;
  the API key never is.
- **Mobile apps (iOS, Android)** — keep file sync for the strings compiled into the app, and if
  the user wants fixes without a store release, add the over-the-air SDK on top (see
  "Mobile apps: over-the-air SDKs" in `integrations.md`). It is a new dependency, so ask first.

Touch as little app code as possible: change the loader, not the components.

## Step 7 — Fill in and ship translations

1. **Auto-translate (ask first).** Confirm the target languages, then `start_auto_translation`
   with explicit `languageKeys` — without them it translates every language. It uses the provider
   last used in the web app; in a fresh project, languages without one default to Google
   Translate, translating from the project's default language (set in Step 3). If it fails with a
   provider or configuration error, pass the message on and point the user to project Settings →
   Auto-translation rather than retrying. Watch progress with `list_jobs`.
2. **Get the result into the app.**
   - File sync: run `simplelocalize download` (or `npm run i18n:download`) and show the diff.
   - CDN: `publish_translations` with `environmentKey: _latest` once, after all changes. Publish to `_production`
     only when the user asks — that is what their live users get.

## Step 8 — Offer automation

Do not set this up unasked; offer it in the summary. For GitHub, the GitHub App (no secrets, opens
PRs with translations) or the GitHub Action; other CI runs the same two CLI commands. The App
itself is connected by the user in project Settings → Integrations; you can write its
`simplelocalize-github.yml`.

For web apps, also offer the Chrome extension for editing translations on the live page: you add
the hidden project/language element to the development or staging layout (see "Chrome extension"
in `integrations.md`); each translator installs the extension and signs in themselves. Templates
are in `automation.md`.

## Step 9 — Summarize

Call `get_setup_status` once more: the steps it still reports as not done are the "Still to do"
and "Next" lines, so the summary matches what the dashboard shows. End with a short summary the
user can act on:

```
SimpleLocalize is set up for <project name> (<n> keys, languages: en, de, fr).

Changed: simplelocalize.yml, .env.example, package.json (i18n:upload, i18n:download), <wiring files>
Daily use: edit en.json → npm run i18n:upload; get translations → npm run i18n:download
Still to do: <e.g. run simplelocalize login, run auto-translation, invite translators>
Next: <offer CI automation>
Project: https://simplelocalize.io/dashboard/projects/?id=<projectToken>
```

## Guardrails

- The API key is a write credential for the whole project. Keep it in the environment or a CI
  secret, never in `simplelocalize.yml`, source code, a client bundle, or a commit.
- Never run `simplelocalize purge`, and never delete keys or languages as part of setup.
- Do not overwrite existing translation files in the repo with downloaded ones before the import
  has been verified — until then the repo is the only complete copy.
- Publish once at the end, not after each change (publishing is rate-limited and every publish is
  visible to apps on that environment).
