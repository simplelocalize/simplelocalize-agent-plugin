# Integrations

Two integration models. Most projects want the first; pick deliberately.

**A — File sync (CLI).** Translation files stay in the repo. The CLI pushes source strings up and
pulls translations back down, usually in CI. The app loads local files exactly as before, works
offline, and ships translations with the build. Default choice.

**B — Runtime fetch (CDN).** The app fetches JSON from `cdn.simplelocalize.io` at startup.
Translations update without a redeploy, at the cost of a network dependency. Good for web apps and
frequently-changing copy.

They combine well: bundle the default language as a fallback, fetch the rest.

## Library → format

| Library / platform | Format | Notes |
|---|---|---|
| i18next / react-i18next / next-i18next | `single-language-json` | `i18next-http-backend` for model B |
| next-intl | `single-language-json` | |
| next-translate | `single-language-json` | |
| vue-i18n / i18next-vue | `single-language-json` | |
| Nuxt i18n | `single-language-json` | |
| Angular (`@angular/localize`) | `xliff:1.2` | |
| ngx-translate | `single-language-json` | |
| Transloco | `single-language-json` | |
| FormatJS / react-intl | `simplelocalize-json` | pairs with `extract --projectType yahoo/react-intl` |
| vue-intl | `simplelocalize-json` | |
| Astro (astro-i18next, astro:i18n) | `single-language-json` | |
| Android | `android-strings` | needs `mappings` for `values/` |
| iOS / macOS | `localizable-xcstrings` | legacy: `localizable-strings` + `-dict` |
| Flutter | `arb` | |
| Java / Spring Boot | `java-properties` | |
| Django | `po-pot` | |
| .NET | `resx` | |
| typesafe-i18n | `single-language-json` | via `@simplelocalize/typesafe-i18n-connector` |
| Browser extension | `browser-extension-json` | |
| Shopify / Webflow | — | dashboard integrations |

## Model A: file sync

Same three steps everywhere; only the format and paths change.

```bash
# 1. push source language
simplelocalize upload \
  --apiKey "$SIMPLELOCALIZE_API_KEY" \
  --uploadPath ./locales/en.json \
  --uploadFormat single-language-json \
  --uploadLanguageKey en \
  --uploadOptions UPDATE_TRANSLATIONS

# 2. fill gaps (optional)
simplelocalize auto-translate --apiKey "$SIMPLELOCALIZE_API_KEY"

# 3. pull everything back
simplelocalize download \
  --apiKey "$SIMPLELOCALIZE_API_KEY" \
  --downloadPath ./locales/{lang}.json \
  --downloadFormat single-language-json
```

Commit the downloaded files, or open a PR with them — see `automation.md`.

### Android

```bash
simplelocalize upload --apiKey "$KEY" \
  --uploadFormat android-strings \
  --uploadPath ./app/src/main/res/values/strings.xml \
  --uploadLanguageKey en

simplelocalize download --apiKey "$KEY" \
  --downloadFormat android-strings \
  --downloadPath ./app/src/main/res/values-{lang}/strings.xml
```

Android's default locale lives in `values/`, not `values-en/`. Map it in `simplelocalize.yml`:

```yaml
mappings:
  lang:
    - languageKey: "en"
      placeholder: ""
    - languageKey: "fr"
      placeholder: "-fr"
```

`extract --projectType google/android` finds key usages in `.java`/`.kt` sources.

### iOS / macOS

```bash
simplelocalize upload   --apiKey "$KEY" --uploadFormat localizable-xcstrings \
  --uploadPath ./Localizable.xcstrings --uploadLanguageKey en
simplelocalize download --apiKey "$KEY" --downloadFormat localizable-xcstrings \
  --downloadPath ./Localizable.xcstrings
```

`.xcstrings` is itself multi-language, so one file covers everything. `extract --projectType
apple/ios-macos` scans sources. For an agency round-trip use `xcloc`.

Sharing one project between Android and iOS? Add `UNIVERSAL_PLACEHOLDERS` to both sides —
see `concepts.md`.

### FormatJS / react-intl

```bash
simplelocalize extract --projectType yahoo/react-intl --searchDir ./src
simplelocalize upload --apiKey "$KEY" \
  --uploadPath ./extraction.json --uploadFormat simplelocalize-json --uploadLanguageKey en
```

`simplelocalize-json` carries `defaultMessage` and `description`, so translator context survives the
trip. The FormatJS CLI's own extraction output is accepted directly.

## Model B: runtime fetch

```javascript
const PROJECT_TOKEN = "5a5b...";                 // public
const ENV = process.env.NODE_ENV === "production" ? "_production" : "_latest";

const messages = await fetch(
  `https://cdn.simplelocalize.io/${PROJECT_TOKEN}/${ENV}/${locale}`
).then(r => r.json());
```

### i18next with `i18next-http-backend`

```javascript
import i18n from "i18next";
import Backend from "i18next-http-backend";
import { initReactI18next } from "react-i18next";

const projectToken = "XXXXXXXX";
const environment = "_latest";

i18n.use(Backend).use(initReactI18next).init({
  fallbackLng: "en",
  backend: {
    loadPath: `https://cdn.simplelocalize.io/${projectToken}/${environment}/{{lng}}`,
    // with namespaces:
    // loadPath: `https://cdn.simplelocalize.io/${projectToken}/${environment}/{{lng}}/{{ns}}`,
  },
});
```

### Mobile apps: over-the-air SDKs

For iOS/macOS and Android, use the OTA SDKs instead of hand-written fetch code. They layer
published translations over the strings compiled into the app, key by key: anything not published,
offline starts and failed refreshes fall back to the bundled `.strings` / String Catalog or
`res/values*/strings.xml`. So they combine with file sync — keep downloading files for the bundle,
and the SDK adds fixes and new languages without a store release. Point debug builds at `_latest`
and release builds at `_production` (cached for about an hour). Plurals stay with the bundled
resources in both SDKs.

**iOS / macOS / tvOS / watchOS** — Swift Package `https://github.com/simplelocalize/simplelocalize-ota-sdk-apple.git`
(branch `main`, no tagged releases yet), module `SimpleLocalizeOTA`:

```swift
import SimpleLocalizeOTA

SimpleLocalize.shared.start(SimpleLocalizeConfiguration(
  projectToken: "5a5b1f...",   // public
  environment: "_production",
  fallbackLanguage: "en"
))
SimpleLocalize.enableBundleIntegration()   // NSLocalizedString, UIKit, storyboards, XIBs
```

`enableBundleIntegration()` does **not** reach SwiftUI `Text("key")` or `String(localized:)`; in
SwiftUI read strings with `Text(simpleLocalized: "home.title")` and add `.simpleLocalizeAware()` so
views refresh when translations arrive.

**Android** — not on Maven yet: clone `https://github.com/simplelocalize/simplelocalize-ota-sdk-android.git`
next to the app and include it as a Gradle module (ask before adding it — it is new code in the
build):

```kotlin
// settings.gradle.kts
include(":simplelocalize-ota")
project(":simplelocalize-ota").projectDir = file("../simplelocalize-ota-sdk-android/simplelocalize-ota")
// app/build.gradle.kts: implementation(project(":simplelocalize-ota"))

// Application.onCreate
SimpleLocalize.start(this, SimpleLocalizeConfiguration(
  projectToken = "5a5b1f...", environment = "_production", fallbackLanguage = "en"))

// base Activity: getString(R.string.…), XML layouts and Compose stringResource go through the SDK
override fun attachBaseContext(newBase: Context) {
  super.attachBaseContext(SimpleLocalize.wrapContext(newBase))
}
```

With `wrapContext`, the translation key is the resource entry name (`R.string.home_title` →
`home_title`), which is what an `android-strings` import already creates. Views on screen are not
redrawn on their own: `SimpleLocalize.addOnTranslationsChangedListener { recreate() }`.

### Reporting missing keys back (development only)

i18next's `saveMissing` can create keys in SimpleLocalize as you code, via
`POST /api/v1/translation-keys/bulk` and `PATCH /api/v2/translations/bulk`.

This needs the **API Key**, which is a write credential — so gate it strictly:

```javascript
const isProduction = process.env.NODE_ENV === "production";

i18n.init({
  saveMissing: !isProduction,   // never in a production bundle
  missingKeyHandler: (languages, namespace, key, fallbackValue) => {
    if (isProduction) return;
    missing.push({ key, namespace: namespace ?? "", language: languages[0], text: fallbackValue ?? "" });
  },
});
```

Two rules the official example depends on but does not state loudly:

1. **The API Key must never reach a production bundle.** Keep it in a dev-only env var and make the
   whole path dead code in production builds.
2. **Batch the reports.** Flush the queue on a timer (~30 s) using the *bulk* endpoints. Firing one
   request per missing key will hit the 60 req/min limit immediately.

If that trade-off is unacceptable, drop `saveMissing` and push keys from CI with the CLI instead.

## Editors and design tools

| Tool | What it does |
|---|---|
| **VS Code extension** | Sidebar, completion, code actions, CLI integration. Works in Cursor too. |
| **IntelliJ plugin** | Tool window, key completion and intentions in the editor. |
| **MCP server** | Exposes the API as tools for Claude/Copilot/Cursor — see `automation.md`. |
| **Figma plugin** | Push text layers as keys, pull translations back, upload screenshots. |
| **Sketch plugin** | Same concept for Sketch. |
| **Chrome extension** | Highlights translations on your website and edits, reviews and screenshots them in Chrome's side panel. |
| **In-context editor** | **Deprecated** — replaced by the Chrome extension; do not add it to new projects. |

### Chrome extension

The page tells the extension which project and language it shows, with one hidden element —
usually only in development or staging builds:

```html
<div data-simplelocalize-project-token="YOUR_PROJECT_TOKEN" data-simplelocalize-language="de" hidden></div>
```

Set `data-simplelocalize-language` to the language the page currently renders (bind it to the
i18n library's current locale). The extension matches translations by their text in that language,
or by a `data-translation-key` attribute (optional `data-translation-namespace`) on the element —
add those only if text matching is ambiguous. The project token is public. Each user installs the
extension from the Chrome Web Store and signs in with their own personal access token; that part
is not something to automate.

## Custom hosting server

Publish to your own S3 / GCS / Azure Blob instead of the SimpleLocalize CDN when you need control
over delivery, retention or region. Settings → Hosting, or
`PATCH /api/v1/hosting/custom-hosting`.

## Full guides

Per-framework walkthroughs live at `https://simplelocalize.io/docs/integrations/<name>/`, e.g.
`/i18next/`, `/next-intl/`, `/vuejs/vue-i18n/`, `/android/`, `/ios-macos/`, `/java/spring-boot/`,
`/django/`, `/format-js/`, `/angular/ngx-translate/`, `/astro/astro-i18next/`, `/shopify/`,
`/webflow/`, `/figma/`, `/vscode/`, `/intellij/`, `/chrome-extension/`, `/ios-macos-ota/`,
`/android-ota/`, `/model-context-protocol/`.
