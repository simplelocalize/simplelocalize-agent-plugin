---
tags: [simplelocalize-setup]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Set up SimpleLocalize in this repository.
Project: "Acme Web" (project token: a1b2c3d4e5f6)
Source language: en. Target languages: de, fr, pl.

Use the SimpleLocalize skill and MCP tools:
1. Detect the framework and i18n library. If there is none, propose one and ask before installing.
2. Find existing translation files and pick the matching SimpleLocalize file format.
3. Import source and existing translations into the project.
4. Create simplelocalize.yml. Read the API key from SIMPLELOCALIZE_API_KEY and never write it to a file.
5. Ask whether to load translations from the CDN or bundle files, then wire it up.
6. Auto-translate missing languages, publish to _latest, and summarize what changed.
Ask before deleting files or overwriting existing translations.

Input files: package.json, messages/en.json, messages/de.json, src/i18n/request.ts, src/app/[locale]/page.tsx
