# SimpleLocalize REST API — endpoint reference

Generated from the official OpenAPI spec — do not edit by hand.
Regenerate with `python3 scripts/generate_api_reference.py --fetch`.

- Spec version: `975c435_2026-11-25_23-20-30`
- Source: https://api.simplelocalize.io/openapi/docs (Swagger UI: https://api.simplelocalize.io/openapi/ui)
- Base URL: `https://api.simplelocalize.io`

Auth schemes (see `references/rest-api.md` for details):
- **Personal Access Token** — `Authorization` header
- **Project API Key** — `X-SimpleLocalize-Token` header

Every response is wrapped as `{"msg": ..., "status": ..., "data": ...}`.
Error responses (400, 402, 403, 404, 409, 429, 500) all return the `ApiError` shape
and are omitted below.

## Translation keys

Project translation key management endpoints

### `DELETE /api/v1/translation-keys`

Delete translation key.

Deletes translation key for a project

- Auth: Project API Key
- Parameters:
  - `key` (query, **required**) — string [minLength 0, maxLength 500]
  - `namespace` (query, optional) — string [minLength 0, maxLength 128]

### `GET /api/v1/translation-keys`

Get translation keys with metadata.

Get translation keys for a project.

All parameters are optional.

Parameters are used for filtering translations by given values, and they are case sensitive and exact match.

Default page size is 100 and maximum page size is 2500. Page size can be changed by `size` parameter.

Default page is 0. Page can be changed by `page` parameter.

- Auth: Project API Key
- Parameters:
  - `key` (query, optional) — string
  - `namespace` (query, optional) — string
  - `sort` (query, optional) — enum: `last_seen_at`, `modified_at`, `created_at`, `deprecated_at`
  - `page` (query, optional) — integer [default `0`, min 0]
  - `size` (query, optional) — integer [default `100`, min 0, max 2500]
  Response `data`: array of objects
    - `key` (optional) — string
    - `namespace` (optional) — string
    - `description` (optional) — string
    - `codeDescription` (optional) — string
    - `createdAt` (optional) — string
    - `createdSource` (optional) — string
    - `lastSeenAt` (optional) — string
    - `lastSeenSource` (optional) — string
    - `charactersLimit` (optional) — integer
    - `deprecated` (optional) — boolean
    - `attributes` (optional) — object
    - `codeReferences` (optional) — array of string
    - `codeReferencesCount` (optional) — integer

### `PATCH /api/v1/translation-keys`

Update translation key.

Updates key, namespace, and/or it's metadata. It throws an error if translation key does not exist or if the new key/namespace combination already exists.

Use query `key` and `namespace` parameters to identify the translation key, and update it with the provided values in the request body.

The last seen date is updated automatically even if there is no changes.

Max size of description and code description is 500 characters, otherwise, the endpoint throws an error.

Set `lock: true` to prevent the translation key from being modified.

To clear the characters limit, set it to -1.

- Auth: Project API Key
- Parameters:
  - `key` (query, **required**) — string
  - `namespace` (query, optional) — string
- Request body (`application/json`):
  - `key` (optional) — string
  - `namespace` (optional) — string
  - `description` (optional) — string [minLength 0, maxLength 500]
  - `codeDescription` (optional) — string [minLength 0, maxLength 500]
  - `charactersLimit` (optional) — integer
  - `deprecated` (optional) — boolean
  - `lock` (optional) — boolean
  - `tags` (optional) — array of string
  - `attributes` (optional) — object
  - `codeReferences` (optional) — array of string

### `POST /api/v1/translation-keys`

Create translation key.

Creates translation key for a project. It throws an error if translation key already exists.

`key` is a required field, and it cannot be null or empty. The endpoint throws an error if `key` is null or empty.

`namespace`, `description` and `codeDescription` are optional fields, and they can be null or empty. Null and empty values are ignored.

Max size of `description` and `codeDescription` is 500 characters, otherwise, the endpoint throws an error.

If `namespace` is not provided, the default namespace is used.

If `description` is not provided, the empty string is used. Description is used for translation key comments that are visible in the editor, and they be edited in the editor.

If `codeDescription` is not provided, the empty string is used. Code description is used for code comments that are visible in the editor, but they cannot be edited in the editor.

If `charactersLimit` is not provided (or -1), then no limit is set.

Set `lock: true` to prevent the translation key from being modified.

Set `deprecated: true` to mark the translation key as deprecated in the Web UI.

- Auth: Project API Key
- Request body (`application/json`):
  - `key` (**required**) — string [minLength 0, maxLength 500]
  - `namespace` (optional) — string [minLength 0, maxLength 128]
  - `description` (optional) — string [minLength 0, maxLength 500]
  - `codeDescription` (optional) — string [minLength 0, maxLength 500]
  - `charactersLimit` (optional) — integer
  - `lock` (optional) — boolean
  - `deprecated` (optional) — boolean
  - `tags` (optional) — array of string
  - `attributes` (optional) — object

### `DELETE /api/v1/translation-keys/bulk`

Delete translation keys in bulk.

Deletes translation keys for a project. In the same manner as the single key delete endpoint.

It doesn't throw an error if translation key doesn't exist, but it returns a list of failures.

You can delete up to 100 translation keys at once.

- Auth: Project API Key
- Request body (`application/json`):
  - `translationKeys` (**required**) — array of any
  Response `data`: object
    - `failures` (optional) — array of any

### `POST /api/v1/translation-keys/bulk`

Create translation keys in bulk.

Creates translation keys for a project. In the same manner as the single key creation endpoint.

It doesn't throw an error if translation key already exists, but it returns a list of failures.

You can create up to 100 translation keys at once.

- Auth: Project API Key
- Request body (`application/json`):
  - `translationKeys` (optional) — array of any
  Response `data`: object
    - `failures` (optional) — array of any

### `PATCH /api/v1/translation-keys/description`

Update translation key description.

Updates the description of a translation key, the one visible and editable in the editor. It throws an error if translation key does not exist.

Use query `key` and `namespace` parameters to identify the translation key.

Empty or null `description` clears it. Max size of description is 500 characters, otherwise, the endpoint throws an error.

- Auth: Project API Key
- Parameters:
  - `key` (query, **required**) — string
  - `namespace` (query, optional) — string
- Request body (`application/json`):
  - `description` (optional) — string [minLength 0, maxLength 500]

### `GET /api/v1/translation-keys/details`

Get translation key details.

Get translation key details for a project

`key` is a required field, and it cannot be null or empty. The endpoint throws an error if `key` is null or empty.

`namespace` is an optional field, and it can be null or empty. Null and empty values are ignored.

If `namespace` is not provided, then an empty namespace is used.



Please not that we may return additional fields in the future.

- Auth: Project API Key
- Parameters:
  - `key` (query, **required**) — string
  - `namespace` (query, optional) — string
  Response `data`: object
    - `key` (optional) — string
    - `namespace` (optional) — string
    - `description` (optional) — string
    - `codeDescription` (optional) — string
    - `createdAt` (optional) — string
    - `createdSource` (optional) — string
    - `lastSeenAt` (optional) — string
    - `lastSeenSource` (optional) — string
    - `charactersLimit` (optional) — integer
    - `tags` (optional) — array of any
    - `deprecated` (optional) — boolean
    - `attributes` (optional) — object
    - `codeReferences` (optional) — array of string
    - `codeReferencesCount` (optional) — integer
    - `screenshotUrl` (optional) — string

### `GET /api/v1/translation-keys/list`

Get all translation keys.

Get all translation keys for a project without metadata, only key and namespace. No pagination required.

- Auth: Project API Key
  Response `data`: array of objects
    - `key` (optional) — string
    - `namespace` (optional) — string

### `POST /api/v1/translation-keys/screenshots`

Upload translation key screenshot.

Uploads translation key screenshot from image encoded in base64. It throws an error if translation key does not exist.

The uploaded screenshot replaces the existing screenshot if it exists.

`key` is a required field, and it cannot be null or empty. The endpoint throws an error if `key` is null or empty.

`namespace` is an optional field, and it can be null or empty. Null and empty values are ignored.

If `namespace` is not provided, then an empty namespace is used.

Max size of screenshot is 2MB for base64, otherwise, the endpoint throws an error.

Only PNG, JPG and JPEG formats are supported, otherwise, the endpoint may throw an error.

- Auth: Project API Key
- Parameters:
  - `key` (query, **required**) — string
  - `namespace` (query, optional) — string
- Request body (`application/json`):
  - `base64` (**required**) — string [minLength 1]

### `POST /api/v1/translation-keys/screenshots/bulk`

Upload translation key screenshot from file.

- Auth: Project API Key
- Request body (`application/json`):
  - `base64` (**required**) — string [minLength 1]
  - `name` (**required**) — string [minLength 1]
  - `ocr` (optional) — array of string
  - `translationKeys` (optional) — array of any

### `POST /api/v1/translation-keys/screenshots/file-upload`

Upload translation key screenshot from file.

Uploads translation key screenshot from a file. It throws an error if translation key does not exist.

The uploaded screenshot replaces the existing screenshot if it exists.

`key` is a required field, and it cannot be null or empty. The endpoint throws an error if `key` is null or empty.

`namespace` is an optional field, and it can be null or empty. Null and empty values are ignored.

If `namespace` is not provided, then an empty namespace is used.

Max size of screenshot is 4MB for file upload, otherwise, the endpoint throws an error.

Only PNG, JPG and JPEG formats are supported, otherwise, the endpoint may throw an error.

- Auth: Project API Key
- Parameters:
  - `key` (query, **required**) — string
  - `namespace` (query, optional) — string
- Request body: `multipart/form-data`, field `file` (binary)

### `DELETE /api/v1/translation-keys/{id}`

Delete translation key by ID.

Deletes translation key by ID. It throws an error if translation key does not exist.

- Auth: Project API Key
- Parameters:
  - `id` (path, **required**) — string

### `PATCH /api/v1/translation-keys/{id}`

Update translation key by ID.

Updates key, namespace, description and/or code description for a project by Translation Key ID. It throws an error if translation key does not exist or if the new key/namespace combination already exists.

Key, namespace, description and code description are optional fields, and they can be null or empty. Null and empty values are ignored, and they are not updated.

The last seen date is updated automatically even if there is no changes.

Max size of description and code description is 500 characters, otherwise, the endpoint throws an error.

To clear the characters limit, set it to -1.

- Auth: Project API Key
- Parameters:
  - `id` (path, **required**) — string
- Request body (`application/json`):
  - `key` (optional) — string
  - `namespace` (optional) — string
  - `description` (optional) — string [minLength 0, maxLength 500]
  - `codeDescription` (optional) — string [minLength 0, maxLength 500]
  - `charactersLimit` (optional) — integer
  - `deprecated` (optional) — boolean
  - `lock` (optional) — boolean
  - `tags` (optional) — array of string
  - `attributes` (optional) — object
  - `codeReferences` (optional) — array of string

### `GET /api/v2/translation-keys/list`

Get all translation keys.

Get all translation keys for a project without metadata, only id, key and namespace. No pagination required.

- Auth: Project API Key
- Parameters:
  - `id` (query, optional) — string
  Response `data`: array of objects
    - `id` (optional) — string
    - `key` (optional) — string
    - `namespace` (optional) — string

## Glossary

Project glossary management endpoints

### `DELETE /api/v1/glossary`

Delete glossary entry.

Deletes a glossary entry with all its translations, matched by the source term.

- Auth: Project API Key
- Parameters:
  - `sourceText` (query, **required**) — string [minLength 1, maxLength 128]

### `GET /api/v1/glossary`

Get glossary entries.

Returns all glossary entries for the project, sorted by the source term.
Every entry contains the source term with its source language and translations for all target languages.

- Auth: Project API Key
  Response `data`: array of objects
    - `sourceText` (optional) — string — Term in the source language
    - `sourceLanguage` (optional) — string — Source language key
    - `caseSensitive` (optional) — boolean — Quality checks match the term and its translations exactly as written, including capitalization
    - `targets` (optional) — array of any — Translations of the term, one per target language

### `POST /api/v1/glossary`

Create glossary entry.

Creates a glossary entry with translations of a term in one or more target languages.
- `sourceLanguage` and every `targets[].targetLanguage` must be existing language keys in the project
- if an entry with the same `sourceText` already exists, its translations are updated instead of duplicated
- `caseSensitive` makes quality checks match the term and its translations exactly as written, including capitalization; omit it to keep the current value
- `targets[].forms` lists alternative forms of a translation (plural, cases) accepted by quality checks; omit it to keep the current forms
- glossary is not available in the Community plan

- Auth: Project API Key
- Request body (`application/json`):
  - `sourceText` (**required**) — string [minLength 1, maxLength 128] — Term in the source language
  - `sourceLanguage` (**required**) — string [minLength 1] — Source language key, must exist in the project
  - `caseSensitive` (optional) — boolean — When true, quality checks match the term and its translations exactly as written, including capitalization. Omitted: keeps the current value for an existing term, false for a new one
  - `targets` (**required**) — array of any — Translations of the term, one per target language
  Response `data`: object
    - `sourceText` (optional) — string — Term in the source language
    - `sourceLanguage` (optional) — string — Source language key
    - `caseSensitive` (optional) — boolean — Quality checks match the term and its translations exactly as written, including capitalization
    - `targets` (optional) — array of any — Translations of the term, one per target language

## Comments

Comments left by the team on translations, e.g. questions or notes for translators

### `GET /api/v1/comments`

Get comments.

Gets comments for a given key and language.

The `Authorization` header with a Personal Access Token is required.

- Auth: Project API Key, Personal Access Token
- Parameters:
  - `namespace` (query, optional) — string
  - `key` (query, **required**) — string
  - `language` (query, **required**) — string
  - `page` (query, optional) — integer [default `0`]
  - `size` (query, optional) — integer [default `100`]
  Response `data`: object
    - `content` (optional) — array of any
    - `page` (optional) — object

### `POST /api/v1/comments`

Create comment.

Creates a new comment for a given key and language.

The `Authorization` header with a Personal Access Token is required — comments are always
attributed to the authenticated user and require write access to the target language.

- Auth: Project API Key, Personal Access Token
- Request body (`application/json`):
  - `namespace` (optional) — string — Namespace of the translation key
  - `key` (**required**) — string [minLength 1] — Translation key
  - `language` (**required**) — string [minLength 1] — Language key the comment is for
  - `content` (**required**) — string [minLength 0, maxLength 2000] — Comment content

## Customers

Customer endpoints for alternative translations

### `GET /api/v1/customers`

getAllCustomers.

- Auth: Project API Key
  Response `data`: array of objects
    - `key` (optional) — string
    - `displayName` (optional) — string
    - `description` (optional) — string

### `POST /api/v1/customers`

createCustomer.

- Auth: Project API Key
- Request body (`application/json`):
  - `key` (**required**) — string [minLength 0, maxLength 40]
  - `displayName` (optional) — string [minLength 0, maxLength 32]
  - `description` (optional) — string [minLength 0, maxLength 255]
  Response `data`: object
    - `key` (optional) — string
    - `displayName` (optional) — string
    - `description` (optional) — string

### `DELETE /api/v1/customers/{customerKey}`

deleteCustomer.

- Auth: Project API Key
- Parameters:
  - `customerKey` (path, **required**) — string

### `GET /api/v1/customers/{customerKey}`

getCustomer.

- Auth: Project API Key
- Parameters:
  - `customerKey` (path, **required**) — string
  Response `data`: object
    - `key` (optional) — string
    - `displayName` (optional) — string
    - `description` (optional) — string

### `PATCH /api/v1/customers/{customerKey}`

updateCustomer.

- Auth: Project API Key
- Parameters:
  - `customerKey` (path, **required**) — string
- Request body (`application/json`):
  - `key` (optional) — string [minLength 0, maxLength 40]
  - `displayName` (optional) — string [minLength 0, maxLength 32]
  - `description` (optional) — string [minLength 0, maxLength 255]
  Response `data`: object
    - `key` (optional) — string
    - `displayName` (optional) — string
    - `description` (optional) — string

## Reports

Project reports

### `GET /api/v1/reports/members`

Get members activity.

Get the activity of project members in a period: translation changes, reviews, translated and reviewed
words and hours spent in the editor. Words are counted in the source language, only for translations
typed or reviewed by hand in the Translation Editor. Without dates, the current month is used. Requires a Personal Token with the `X-Project-Token`
header, since the report lists the names and emails of members.

- Auth: Personal Access Token
- Parameters:
  - `startDate` (query, optional) — string
  - `endDate` (query, optional) — string
  Response `data`: array of objects
    - `name` (optional) — string
    - `email` (optional) — string
    - `changes` (optional) — integer
    - `reviews` (optional) — integer
    - `translatedWords` (optional) — integer
    - `reviewedWords` (optional) — integer
    - `hours` (optional) — number

## Projects

Project management

### `DELETE /api/v1/projects/{projectToken}/contributors`

Remove contributor from project.

Remove a contributor from the project

- Auth: Personal Access Token
- Parameters:
  - `projectToken` (path, **required**) — string
- Request body (`application/json`):
  - `email` (**required**) — string [minLength 1]

### `GET /api/v1/projects/{projectToken}/contributors`

Get project contributors.

Get all contributors of the project.
- Requires Personal Token for authentication and the project must be on a paid plan to manage contributors.
- Every contributor has a name, email, status and role.
- Translators can have assigned languages, tags, and customers with access levels.
- Status can be either `ACCEPTED` or `INVITED`.
- Role can be either `TRANSLATOR`, `ADMIN` or `OWNER`.

### Permissions

Available permissions for `TRANSLATOR` role:
- `VIEW_ACTIVITY`
- `IMPORT_FILES`
- `EXPORT_FILES`
- `MANAGE_TRANSLATION_KEYS`
- `MANAGE_LANGUAGES`
- `AUTO_TRANSLATE`
- `CHANGE_TRANSLATIONS`
- `REVIEW_TRANSLATIONS`
- `CHANGE_CUSTOMER_TRANSLATIONS`
- `REVIEW_CUSTOMER_TRANSLATIONS`
- `CHANGE_DESCRIPTION`
- `PUBLISH_TRANSLATIONS`
- `ACCESS_COMMENTS`

Access levels: `ALLOW` and `DENY`.


### Language access levels:
- `WRITE_READ` means the contributor can perform the action.
- `READ` means the contributor can read the translations, but cannot write them.
- `HIDDEN` means the contributor cannot perform the action.


### Tag and Customer access levels:
- `WRITE_READ` means the contributor can perform the action.
- `HIDDEN` means the contributor cannot perform the action.

- Auth: Personal Access Token
- Parameters:
  - `projectToken` (path, **required**) — string
  Response `data`: array of objects
    - `name` (optional) — string
    - `email` (optional) — string
    - `status` (optional) — enum: `INVITED`, `ACCEPTED`
    - `role` (optional) — enum: `OWNER`, `ADMIN`, `DEVELOPER`, `TRANSLATOR`
    - `permissions` (optional) — array of any
    - `assignedLanguages` (optional) — array of any
    - `defaultLanguageAccess` (optional) — enum: `WRITE_READ`, `READ`, `HIDDEN`
    - `assignedTags` (optional) — array of any
    - `defaultTagAccess` (optional) — enum: `WRITE_READ`, `HIDDEN`
    - `assignedCustomers` (optional) — array of any
    - `defaultCustomerAccess` (optional) — enum: `WRITE_READ`, `HIDDEN`

### `POST /api/v1/projects/{projectToken}/contributors`

Invite project contributor.

Invite a new contributor to the project. The contributor will receive an email with an invitation link same as in the web app.
- The contributor will be able to accept the invitation and join the project.
- The endpoint requires Personal Token for authentication and the project must be on a paid plan to manage contributors.
- The endpoint is rate-limited to 1 request per second.
- The request body must contain the contributor's email, role, and optional assigned languages, tags, and customers.
- The role can be either `TRANSLATOR` or `ADMIN`. Only `TRANSLATOR` role allows to define assigned languages, tags, and customers.
- The assigned languages, tags, and customers must be defined in the request body.
- The default access level for languages, tags, and customers can be defined in the request body.

### Translator role permissions

- `VIEW_ACTIVITY`
- `IMPORT_FILES`
- `EXPORT_FILES`
- `MANAGE_TRANSLATION_KEYS`
- `MANAGE_LANGUAGES`
- `AUTO_TRANSLATE`
- `CHANGE_TRANSLATIONS`
- `REVIEW_TRANSLATIONS`
- `CHANGE_CUSTOMER_TRANSLATIONS`
- `REVIEW_CUSTOMER_TRANSLATIONS`
- `CHANGE_DESCRIPTION`
- `PUBLISH_TRANSLATIONS`
- `ACCESS_COMMENTS`

Access levels: `ALLOW` and `DENY`.

### Language access levels:
- `WRITE_READ` means the contributor can perform the action.
- `READ` means the contributor can read the translations, but cannot write them.
- `HIDDEN` means the contributor cannot perform the action.


### Tag and Customer access levels:
- `WRITE_READ` means the contributor can perform the action.
- `HIDDEN` means the contributor cannot perform the action.

- Auth: Personal Access Token
- Parameters:
  - `projectToken` (path, **required**) — string
- Request body (`application/json`):
  - `email` (**required**) — string [minLength 1] — Email of the contributor. Must be a valid email address.
  - `role` (**required**) — enum: `TRANSLATOR`, `ADMIN`, `DEVELOPER` — Role of the contributor. Only 'TRANSLATOR' role allows to define assigned languages, tags, and customers. 'DEVELOPER' has the same access as 'ADMIN', except for the project Settings tab and managing project members.
  - `assignedLanguages` (optional) — array of any — Assigned languages with access levels. Only applicable if role is 'TRANSLATOR'.
  - `defaultLanguageAccess` (optional) — enum: `ALLOW`, `DENY` — Default access level for languages. Only applicable if role is 'TRANSLATOR'.
  - `assignedTags` (optional) — array of any — Assigned tags with access levels. Only applicable if role is 'TRANSLATOR'.
  - `defaultTagAccess` (optional) — enum: `ALLOW`, `DENY` — Default access level for tags. Only applicable if role is 'TRANSLATOR'.
  - `assignedCustomers` (optional) — array of any — Assigned customers with access levels. Only applicable if role is 'TRANSLATOR'.
  - `defaultCustomerAccess` (optional) — enum: `ALLOW`, `DENY` — Default access level for customers. Only applicable if role is 'TRANSLATOR'.
  - `permissions` (optional) — array of any — List of permissions for the contributor. If not provided, default permissions will be assigned based on the role.

### `GET /api/v2/project`

Get project details.

Get all project details

- Auth: Project API Key
  Response `data`: object
    - `name` (optional) — string
    - `projectToken` (optional) — string
    - `languages` (optional) — array of any
    - `customers` (optional) — array of any
    - `namespaces` (optional) — array of any
    - `environments` (optional) — array of any
    - `keys` (optional) — integer
    - `unpublishedChanges` (optional) — integer
    - `translatedPercentage` (optional) — number
    - `lastActivityAt` (optional) — string
    - `lastEditedAt` (optional) — string
    - `createdAt` (optional) — string
    - `translatedKeysByLanguage` (optional) — object
    - `hostingResources` (optional) — array of any

### `GET /api/v2/project/access`

Get project access.

Get the role, allowed permissions and language access of the authenticated user in the project.
Requires Personal Token and `X-Project-Token` header.

- Auth: Personal Access Token
  Response `data`: object
    - `role` (optional) — enum: `OWNER`, `ADMIN`, `DEVELOPER`, `TRANSLATOR`
    - `permissions` (optional) — array of enum: `VIEW_ACTIVITY`, `IMPORT_FILES`, `EXPORT_FILES`, `MANAGE_TRANSLATION_KEYS`, `MANAGE_LANGUAGES`, `AUTO_TRANSLATE`, `CHANGE_TRANSLATIONS`, `REVIEW_TRANSLATIONS`, `REVIEW_CUSTOMER_TRANSLATIONS`, `CHANGE_CUSTOMER_TRANSLATIONS`, `CHANGE_DESCRIPTION`, `PUBLISH_TRANSLATIONS`, `ACCESS_COMMENTS`
    - `languages` (optional) — array of any

### `GET /api/v2/projects`

List projects.

List all projects. Requires Personal Token and returns only projects for the authenticated user.

- Auth: Personal Access Token
- Parameters:
  - `sort` (query, optional) — enum: `alphabetical`, `translation_progress`, `number_of_keys`, `number_of_languages`, `number_of_members`, `last_edited`, `last_activity`, `created` [default `alphabetical`] — Select sorting method, default is alphabetical, case insensitive
  Response `data`: array of objects
    - `name` (optional) — string
    - `projectToken` (optional) — string
    - `apiKey` (optional) — string
    - `languages` (optional) — array of any
    - `customers` (optional) — array of any
    - `namespaces` (optional) — array of any
    - `keys` (optional) — integer
    - `unpublishedChanges` (optional) — integer
    - `translatedPercentage` (optional) — number
    - `lastActivityAt` (optional) — string
    - `lastEditedAt` (optional) — string
    - `createdAt` (optional) — string
    - `translatedKeysByLanguage` (optional) — object
    - `features` (optional) — array of string

### `POST /api/v2/projects`

Create project.

Create a new project

- Auth: Personal Access Token
- Request body (`application/json`):
  - `name` (**required**) — string [minLength 1, maxLength 100]
  Response `data`: object
    - `name` (optional) — string
    - `languages` (optional) — array of any
    - `customers` (optional) — array of any
    - `projectToken` (optional) — string
    - `apiKey` (optional) — string
    - `keys` (optional) — integer
    - `unpublishedChanges` (optional) — integer
    - `translatedPercentage` (optional) — number
    - `translatedKeysByLanguage` (optional) — object

## File import & export

Endpoints for importing and exporting files

### `GET /api/v1/file-formats`

getFileFormats.

  Response `data`: object
    - `fileFormats` (optional) — array of any

### `POST /api/v2/import`

Import translations from file.

Import translations to file

- Auth: Project API Key
- Parameters:
  - `uploadFormat` (query, **required**) — enum: `android`, `android-strings`, `android-xml`, `csv-translations`, `tsv`, `excel`, `java-properties`, `localizable-xcstrings`, `localizable-strings`, `localizable-strings-dict`, `po-pot`, `php-array`, `string-resources`, `simplelocalize-json`, `single-language-json`, `multi-language-json`, `javascript`, `module-exports`, `yaml`, `qt-linguist`, `resx`
  - `importOptions` (query, optional) — array of enum: `PUBLISH_AFTER_IMPORT`, `REPLACE_TRANSLATION_IF_FOUND`, `TRIM_LEADING_TRAILING_SPACES`, `UNESCAPE_NEW_LINES`, `UNESCAPE_SINGLE_QUOTES`, `SHEETS_AS_NAMESPACES`, `MULTI_LANGUAGE`, `LANGUAGES_NESTED`
  - `languageKey` (query, optional) — string
  - `customerId` (query, optional) — string
  - `namespace` (query, optional) — string
  - `tags` (query, optional) — array of string
- Request body: `multipart/form-data`, field `file` (binary)
  Response `data`: object
    - `numberOfKeysFound` (optional) — integer
    - `numberOfUniqueKeysFound` (optional) — integer
    - `foundLanguages` (optional) — array of any
- Guide: https://simplelocalize.io/docs/api/import-translations/

### `GET /api/v4/export`

Export translations to file(s).

- Auth: Project API Key
- Parameters:
  - `downloadFormat` (query, optional) — enum: `android`, `android-strings`, `android-xml`, `csv-translations`, `tsv`, `excel`, `java-properties`, `localizable-xcstrings`, `localizable-strings`, `localizable-strings-dict`, `po-pot`, `php-array`, `string-resources`, `simplelocalize-json`, `single-language-json`, `multi-language-json`, `javascript`, `module-exports`, `yaml`, `qt-linguist`, `resx`
  - `downloadOptions` (query, optional) — array of enum: `SPLIT_BY_LANGUAGES`, `SPLIT_BY_NAMESPACES`, `INCLUDE_DESCRIPTIONS`, `ONLY_NOT_TRANSLATED`, `ONLY_TRANSLATED`, `WRITE_NESTED`, `ESCAPE_NEW_LINES`, `ESCAPE_SINGLE_QUOTES`, `ZIP_FILES`, `SHEETS_AS_NAMESPACES`, `MULTI_LANGUAGE`, `LANGUAGES_NESTED`
  - `languageKeys` (query, optional) — array of string
  - `tags` (query, optional) — array of string
  - `languageOrder` (query, optional) — array of string
  - `customerId` (query, optional) — string
  - `namespace` (query, optional) — string
  - `sort` (query, optional) — enum: `DEFAULT`, `NEWEST_KEYS_FIRST`, `NEWEST_KEYS_LAST`, `NAMESPACES`, `IMPORT_ORDER`
  Response `data`: object
    - `files` (optional) — array of any
- Guide: https://simplelocalize.io/docs/api/export-translations/

## Hosting

Translation Hosting management endpoints

### `PATCH /api/v1/hosting/custom-hosting`

Update custom translation hosting settings.

The endpoint is used for updating custom translation hosting provider credentials (e.g. AWS S3, Azure Blob Storage, Google Cloud Storage).
The connection is verified before the settings are saved - if verification fails, the settings are not updated and the endpoint returns an error.

- Auth: Project API Key
- Request body (`application/json`):
  - `provider` (**required**) — enum: `NONE`, `AMAZON_S3`, `AZURE_BLOB_STORAGE`, `GOOGLE_CLOUD_STORAGE` — Custom translation hosting provider. Use 'NONE' to disable custom hosting.
  - `accessKey` (optional) — string — AWS S3 access key
  - `secretKey` (optional) — string — AWS S3 secret key
  - `region` (optional) — string — AWS S3 region
  - `bucket` (optional) — string — AWS S3 bucket name
  - `accountName` (optional) — string — Azure Storage account name
  - `accountKey` (optional) — string — Azure Storage account key
  - `containerName` (optional) — string — Azure Blob Storage container name
  - `credentialsJson` (optional) — string — Google Cloud Storage credentials JSON
  - `pathPrefix` (optional) — string — Optional path prefix (folder) in the bucket/container where translation files are stored

### `GET /api/v2/environments`

Get all environments.

The endpoint is used for getting all environments in the project.
It returns a list of environments with their details, including the latest and production environments.

- Auth: Project API Key
  Response `data`: array of objects
    - `key` (optional) — string
    - `name` (optional) — string
    - `color` (optional) — string
    - `type` (optional) — enum: `DEFAULT`, `CUSTOM`

### `POST /api/v2/environments`

Create a new environment.

The endpoint is used for creating a new environment in the project.
- You can create a custom environment with a unique key, name, and color.
- The created environment can be used for publishing translations.
- The environment key must be unique within the project and cannot be one of the reserved keys: `_latest`, `_production`.

- Auth: Project API Key
- Request body (`application/json`):
  - `key` (**required**) — string [minLength 3, maxLength 32] — Unique key for the environment. Must be lowercase, contain only letters, numbers, and dashes.
  - `name` (**required**) — string [minLength 3, maxLength 32] — Name of the environment. Can contain letters, numbers, spaces, underscores, and dashes.
  - `color` (**required**) — string [minLength 6, maxLength 6] — Color of the environment in hex format for Web UI. Must be 6 characters long and valid hex color.

### `GET /api/v2/environments/{environmentKey}`

Get hosting status for given environment.

The endpoint is used for getting hosting status for given environment.

- Auth: Project API Key
- Parameters:
  - `environmentKey` (path, **required**) — string
  Response `data`: object
    - `numberOfKeys` (optional) — integer
    - `numberOfLanguages` (optional) — integer
    - `numberOfNonEmptyTranslations` (optional) — integer
    - `createdAt` (optional) — string
    - `labels` (optional) — array of string
    - `resources` (optional) — array of any

### `POST /api/v2/environments/{environmentKey}/publish`

Publish translations to given environment.

The endpoint is used for publishing translations for given environment.
- By default, every project has two Translation Hosting environments (`_latest` and `_production`) and Translation Editor environment.
- Publication always (if not specified differently in the project settings) happens from the Translation Editor environment to the `_latest` environment, and then to the `_production` environment.
- There is no way to change this flow other than creating a custom environment in the project settings.
- In order to publish translations to the Production environment, you need use `_production` as 'environmentKey' parameter.
- In order to publish translations to the Latest environment, you need use `_latest` as `environmentKey` parameter.
- In order to publish translations to the custom environment, you need use your custom environment key as `environmentKey` parameter.
- Labels can be specified only for the Latest environment.
- To publish only selected translation keys to the Latest environment (equivalent of 'Publish selected keys' in the Translation Editor), pass `translationKeys` (up to 100 key/namespace pairs). Unpublished changes in other keys stay unpublished.

- Auth: Project API Key
- Parameters:
  - `environmentKey` (path, **required**) — string
- Request body (`application/json`):
  - `labels` (optional) — array of string
  - `translationKeys` (optional) — array of any

## Activity

Project activity

### `GET /api/v1/activity`

Get project activity.

Get project activity. Maximum page size is 50, default page size is 10. You can fetch up to 500 latest entries for the project.

- Auth: Project API Key
- Parameters:
  - `page` (query, optional) — integer [default `0`, min 0]
  - `size` (query, optional) — integer [default `10`, min 1, max 50]
  Response `data`: array of objects
    - `id` (optional) — string
    - `type` (optional) — enum: `IMPORT`, `REVERT`, `EXPORT`, `CHANGE`, `PUBLICATION`, `ENVIRONMENT_PUBLICATION`, `AUTO_TRANSLATION_SUCCESS`, `AUTO_TRANSLATION_FAILED`, `TEST`, `SNAPSHOT_CREATE`, `SNAPSHOT_RESTORE`, `PROJECT_PURGE`, `BACKUP_CREATE`, `BACKUP_RESTORE`, `SUGGESTION_CREATE`, `COMMENT_CREATE`, `QUALITY_CHECK`, `TRANSLATORS_NOTIFIED`
    - `source` (optional) — enum: `WEB_EDITOR`, `FILE_IMPORT`, `CLI`, `API`, `WEB`, `AUTOMATION`, `AI`, `FIGMA`, `INTELLIJ`, `VSCODE`, `GITHUB`, `SHOPIFY`, `WEBFLOW`, `APP_STORE`, `GOOGLE_PLAY`
    - `user` (optional) — string
    - `numberOfKeys` (optional) — integer
    - `numberOfLanguages` (optional) — integer
    - `numberOfChanges` (optional) — integer
    - `running` (optional) — boolean
    - `environment` (optional) — object
    - `createdAt` (optional) — string

### `GET /api/v1/activity/{activityId}/changes`

Get project activity changes.

List of all changes for the given activity id

- Auth: Project API Key
- Parameters:
  - `activityId` (path, **required**) — string
  Response `data`: array of objects
    - `action` (optional) — enum: `CREATE_KEY`, `DELETE_KEY`, `CHANGE_KEY`, `CHANGE_TRANSLATION`, `CHANGE_REVIEW_STATUS`, `CREATE_LANGUAGE`, `CHANGE_LANGUAGE`, `DELETE_LANGUAGE`, `CREATE_CUSTOMER`, `CHANGE_CUSTOMER`, `DELETE_CUSTOMER`
    - `key` (optional) — string
    - `namespace` (optional) — string
    - `oldNamespace` (optional) — string
    - `oldKey` (optional) — string
    - `newNamespace` (optional) — string
    - `newKey` (optional) — string
    - `word` (optional) — string
    - `oldWord` (optional) — string
    - `language` (optional) — string
    - `overrideKey` (optional) — string
    - `reviewStatus` (optional) — enum: `NOT_REVIEWED`, `REVIEWED`, `REVIEWED`, `NOT_REVIEWED`
    - `deprecatedAt` (optional) — string
    - `occurred` (optional) — string
    - `autoTranslatedBy` (optional) — string

## Community

Translation suggestions from the community: your users suggest better translations, you decide which ones to accept

### `GET /api/v1/community/suggestions`

Get suggestions.

Gets translation suggestions for a given key and language.

The `Authorization` header with a Personal Access Token is optional here.

- Auth: Project API Key, Personal Access Token
- Parameters:
  - `namespace` (query, optional) — string
  - `key` (query, **required**) — string
  - `language` (query, **required**) — string
  - `page` (query, optional) — integer [default `0`]
  - `size` (query, optional) — integer [default `100`]
  Response `data`: object
    - `content` (optional) — array of any
    - `page` (optional) — object

### `POST /api/v1/community/suggestions`

Create suggestion.

Creates a new translation suggestion for a given key and language.

The `Authorization` header with a Personal Access Token is optional here — if the project
has anonymous suggestions enabled for the given language, the suggestion is created without
attributing it to any user.

- Auth: Project API Key, Personal Access Token
- Request body (`application/json`):
  - `namespace` (optional) — string — Namespace of the translation key
  - `key` (**required**) — string [minLength 1] — Translation key
  - `language` (**required**) — string [minLength 1] — Language key the suggestion is for
  - `suggestedTranslation` (**required**) — string [minLength 0, maxLength 30000] — Suggested translation text
  - `content` (**required**) — string [minLength 0, maxLength 2000] — Comment explaining the suggestion

### `GET /api/v1/suggestions`

Get suggestions (deprecated).

Deprecated, use `GET /api/v1/community/suggestions` instead. Works the same way.

- Auth: Project API Key, Personal Access Token
- Parameters:
  - `namespace` (query, optional) — string
  - `key` (query, **required**) — string
  - `language` (query, **required**) — string
  - `page` (query, optional) — integer [default `0`]
  - `size` (query, optional) — integer [default `100`]
  Response `data`: object
    - `content` (optional) — array of any
    - `page` (optional) — object

### `POST /api/v1/suggestions`

Create suggestion (deprecated).

Deprecated, use `POST /api/v1/community/suggestions` instead. Works the same way.

- Auth: Project API Key, Personal Access Token
- Request body (`application/json`):
  - `namespace` (optional) — string — Namespace of the translation key
  - `key` (**required**) — string [minLength 1] — Translation key
  - `language` (**required**) — string [minLength 1] — Language key the suggestion is for
  - `suggestedTranslation` (**required**) — string [minLength 0, maxLength 30000] — Suggested translation text
  - `content` (**required**) — string [minLength 0, maxLength 2000] — Comment explaining the suggestion

## Tags

Tags management

### `GET /api/v1/tags`

Get project tags.

Returns a list of tags for a project.

- Auth: Project API Key
  Response `data`: array of objects
    - `name` (optional) — string
    - `color` (optional) — string
    - `usageCount` (optional) — integer

### `POST /api/v1/tags`

Create tag.

Creates a tag for a project. It throws an error if the tag already exists.
- `color` must be a valid HEX color code (e.g. FF5733) without the leading `#`
- `name` must be between 2 and 16 characters and can contain only letters, numbers, spaces, underscores, dashes and dots.

- Auth: Project API Key
- Request body (`application/json`):
  - `name` (optional) — string — Tag name
  - `color` (optional) — string — Tag color

### `DELETE /api/v1/tags/{tagName}`

Delete tag.

Deletes a tag for a project.

- Auth: Project API Key
- Parameters:
  - `tagName` (path, **required**) — string [minLength 2, maxLength 16]

### `PATCH /api/v1/tags/{tagName}`

Update tag.

Updates a tag for a project. It throws an error if the tag does not exist.

- Auth: Project API Key
- Parameters:
  - `tagName` (path, **required**) — string [minLength 2, maxLength 16]
- Request body (`application/json`):
  - `name` (optional) — string — Tag name
  - `color` (optional) — string — Tag color

## Translations

Project translation management endpoints

### `GET /api/v2/translations`

Get translations.

Get translations for a project

- Auth: Project API Key
- Parameters:
  - `key` (query, optional) — string — Filter by translation key
  - `namespace` (query, optional) — string — Filter by namespace
  - `language` (query, optional) — string — Filter by language key
  - `text` (query, optional) — string [minLength 3] — Search by translation text (case-insensitive, uses 'contains'). Minimum length: 3 characters. Limits results to 10.
  - `query` (query, optional) — string [minLength 3] — Search by translation text or translation key (case-insensitive, uses 'contains'). Minimum length: 3 characters. Limits results to 10.
  - `textStatus` (query, optional) — enum: `EMPTY`, `NOT_EMPTY` — Filter by translation text status
  - `customerId` (query, optional) — string — Filter by customer id (Business plan only)
  - `baseOnly` (query, optional) — boolean [default `False`] — Use `true` to get translations without customer translations, default value is `false` (Business plan only)
  - `reviewStatus` (query, optional) — enum: `REVIEWED`, `NOT_REVIEWED` — Filter by review status
  - `page` (query, optional) — integer [default `0`, min 0] — Page number
  - `size` (query, optional) — integer [default `100`, min 1, max 2500] — Page size
  - `sortBy` (query, optional) — enum: `lastModifiedAt` — Sort by field
  - `sortOrder` (query, optional) — enum: `asc`, `desc` [default `desc`] — Sort order
  - `version` (query, optional) — enum: `REVIEWED` — Use `REVIEWED` to get last reviewed version of translations if exists, otherwise it returns empty text
  Response `data`: object

### `PATCH /api/v2/translations`

Update single translation.

Updates a single translation.

It throws an error if the translation key (with optional namespace), language key or customerId does not exist.

`key` and `language` are required fields.

`text` and `reviewStatus` are the fields that can be updated.

If `text` is not provided, then the translation is not updated.

If `reviewStatus` is not provided, then the translation is marked as `NOT_REVIEWED`. Allowed values are `REVIEWED` and `NOT_REVIEWED`.

- Auth: Project API Key
- Request body (`application/json`):
  - `key` (**required**) — string [minLength 1]
  - `language` (**required**) — string [minLength 1]
  - `text` (**required**) — string [minLength 0, maxLength 30000]
  - `customerId` (optional) — string
  - `namespace` (optional) — string
  - `reviewStatus` (optional) — enum: `REVIEWED`, `NOT_REVIEWED`

### `PATCH /api/v2/translations/bulk`

Update translations in bulk.

Updates translations in bulk with a single request.

It returns a list of failed translation updates with error messages.

You can update up to 100 translations at once.

- Auth: Project API Key
- Request body (`application/json`):
  - `translations` (optional) — array of any
  Response `data`: object
    - `failures` (optional) — array of any

## QA checks

Translation quality checks

### `GET /api/v1/qa/issues`

Get QA issues.

Get the number of open QA issues in the project by language, check type and severity.

- Auth: Project API Key, Personal Access Token
  Response `data`: object
    - `groups` (optional) — array of any

### `GET /api/v1/qa/issues/translations`

Get translations with QA issues.

Get the translations with open QA issues: key, namespace, language, text, check type, severity and how many
times the issue was found. The most severe issues come first. Customer-specific translations are not included.

- Auth: Project API Key, Personal Access Token
- Parameters:
  - `language` (query, optional) — string
  - `type` (query, optional) — enum: `CAPITALIZATION`, `PUNCTUATION`, `WHITESPACE`, `LENGTH`, `LINEBREAK`, `VARIABLE`, `HTML`, `UNICODE`, `REPETITION`, `LINK`, `EMAIL`, `ICU_MESSAGE_FORMAT`, `MEANING`, `DATES`, `GLOSSARY`, `JSON`
  - `severity` (query, optional) — enum: `HINT`, `LOW`, `MEDIUM`, `HIGH`
  - `page` (query, optional) — integer [default `0`, min 0]
  - `size` (query, optional) — integer [default `100`, min 1, max 500]
  Response `data`: object
    - `content` (optional) — array of any
    - `page` (optional) — object

### `POST /api/v1/qa/validate`

Run QA checks.

Start a job that runs quality checks for the whole project. Not available in the Community plan.

- Auth: Project API Key, Personal Access Token
  Response `data`: object
    - `jobId` (optional) — string
    - `progress` (optional) — number
    - `status` (optional) — string
    - `type` (optional) — string
    - `source` (optional) — string
    - `message` (optional) — string
    - `createdAt` (optional) — string
    - `metadata` (optional) — object
    - `errorDetails` (optional) — string

## Auto-translation

Auto-translation endpoints

### `POST /api/v1/auto-translate`

Auto-translate single text.

Auto-translate single text for a project

- Auth: Project API Key
- Request body (`application/json`):
  - `targetLanguage` (**required**) — string [minLength 1] — Provider target language key
  - `targetProjectLanguage` (optional) — string — Project target language key (optional). It's required to load additional information about the target language (e.g. DeepL glossary).
  - `deeplFormality` (optional) — enum: `default, more, less` — DeepL formality
  - `description` (optional) — string — Description that will be used as a context for translation. It's useful for better translation quality.
  - `translationProvider` (**required**) — enum: `GOOGLE_TRANSLATE`, `DEEPL`, `OPEN_AI`, `OPEN_ROUTER`, `CUSTOM_AI`, `ANTHROPIC`, `GEMINI` — Provider for auto-translation
  - `sourceText` (**required**) — string [minLength 1] — Source text to translate
  - `sourceProjectLanguage` (optional) — string — Project source language key (optional). It's required to load additional information about the source language (e.g. DeepL glossary).
  - `sourceLanguage` (optional) — string — Provider source language key (optional). If not provided, the source language will be detected automatically.
  Response `data`: object
    - `translatedText` (optional) — string

### `GET /api/v2/jobs`

Get jobs.

Get jobs for a project.

- Auth: Project API Key
- Parameters:
  - `status` (query, optional) — string
  Response `data`: array of objects
    - `jobId` (optional) — string
    - `progress` (optional) — number
    - `status` (optional) — string
    - `type` (optional) — string
    - `source` (optional) — string
    - `message` (optional) — string
    - `createdAt` (optional) — string
    - `metadata` (optional) — object
    - `errorDetails` (optional) — string

### `POST /api/v2/jobs/auto-translate`

Create auto-translation jobs.

Create auto-translation jobs for a project and one or more languages

- Auth: Project API Key
- Request body (`application/json`):
  - `languageKeys` (optional) — array of string — Project source language keys, if not provided then all languages will be translated. Auto-translation configuration will be used from the last auto-translation job.
  - `options` (optional) — enum: `FORCE_REPLACE`, `USE_TRANSLATION_KEYS` — Options for auto-translation
  Response `data`: array of objects
    - `jobId` (optional) — string
    - `progress` (optional) — number
    - `state` (optional) — string
    - `type` (optional) — string
    - `message` (optional) — string
    - `started` (optional) — string
    - `metadata` (optional) — object

### `GET /api/v2/jobs/{jobId}`

Get job.

Get job for a project by jobId.

- Auth: Project API Key
- Parameters:
  - `jobId` (path, **required**) — string
  Response `data`: object
    - `jobId` (optional) — string
    - `progress` (optional) — number
    - `status` (optional) — string
    - `type` (optional) — string
    - `source` (optional) — string
    - `message` (optional) — string
    - `createdAt` (optional) — string
    - `metadata` (optional) — object
    - `errorDetails` (optional) — string

## Languages

Project language management endpoints

### `GET /api/v1/languages`

Get languages.

Returns all languages for the project. The response contains a list of language objects with their keys and names.

- Auth: Project API Key
  Response `data`: array of objects
    - `key` (optional) — string
    - `name` (optional) — string

### `POST /api/v1/languages`

createLanguage.

- Auth: Project API Key
- Request body (`application/json`):
  - `key` (**required**) — string [minLength 1, maxLength 20]
  - `name` (optional) — string [minLength 0, maxLength 200]
  Response `data`: object
    - `key` (optional) — string
    - `name` (optional) — string

### `DELETE /api/v1/languages/{languageKey}`

deleteLanguage.

- Auth: Project API Key
- Parameters:
  - `languageKey` (path, **required**) — string

### `GET /api/v1/languages/{languageKey}`

getLanguage.

- Auth: Project API Key
- Parameters:
  - `languageKey` (path, **required**) — string
  Response `data`: object
    - `key` (optional) — string
    - `name` (optional) — string

### `PATCH /api/v1/languages/{languageKey}`

updateLanguage.

- Auth: Project API Key
- Parameters:
  - `languageKey` (path, **required**) — string
- Request body (`application/json`):
  - `key` (optional) — string [minLength 0, maxLength 20]
  - `name` (optional) — string [minLength 0, maxLength 200]
  Response `data`: object
    - `key` (optional) — string
    - `name` (optional) — string
