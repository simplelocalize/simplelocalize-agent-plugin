#!/usr/bin/env bash
# Authenticated curl wrapper for the SimpleLocalize REST API.
#
# Usage:
#   slapi.sh <METHOD> <PATH> [QUERY] [BODY]
#
#   METHOD  GET | POST | PATCH | DELETE ...
#   PATH    endpoint path, e.g. /api/v2/translations
#   QUERY   raw query string without '?', e.g. 'language=en&size=500'
#   BODY    JSON string, or @/path/to/file.json
#
# Auth (pick one):
#   SIMPLELOCALIZE_API_KEY         -> X-SimpleLocalize-Token  (project scope, default)
#   SIMPLELOCALIZE_PERSONAL_TOKEN  -> Authorization           (account scope, Projects API)
#     Force the personal token with SL_AUTH=personal.
#
# Examples:
#   slapi.sh GET  /api/v2/translations 'language=en&textStatus=EMPTY'
#   slapi.sh POST /api/v1/translation-keys '' '{"key":"HELLO_WORLD"}'
#   slapi.sh POST /api/v1/translation-keys/bulk '' @keys.json
#   SL_AUTH=personal slapi.sh GET /api/v2/projects

set -euo pipefail

BASE_URL="${SIMPLELOCALIZE_BASE_URL:-https://api.simplelocalize.io}"

if [ $# -lt 2 ]; then
  sed -n '2,25p' "$0" | sed 's/^# \{0,1\}//'
  exit 64
fi

method="$1"
path="$2"
query="${3:-}"
body="${4:-}"

case "${path}" in
  /*) ;;
  *) path="/${path}" ;;
esac

url="${BASE_URL}${path}"
[ -n "${query}" ] && url="${url}?${query}"

auth_mode="${SL_AUTH:-project}"
if [ "${auth_mode}" = "personal" ]; then
  : "${SIMPLELOCALIZE_PERSONAL_TOKEN:?set SIMPLELOCALIZE_PERSONAL_TOKEN}"
  auth_header="Authorization: ${SIMPLELOCALIZE_PERSONAL_TOKEN}"
else
  : "${SIMPLELOCALIZE_API_KEY:?set SIMPLELOCALIZE_API_KEY (or SL_AUTH=personal)}"
  auth_header="X-SimpleLocalize-Token: ${SIMPLELOCALIZE_API_KEY}"
fi

args=(--silent --show-error --request "${method}" --url "${url}" --header "${auth_header}")

if [ -n "${body}" ]; then
  args+=(--header 'Content-Type: application/json' --data "${body}")
fi

# Surface the HTTP status without corrupting the JSON body on stdout.
args+=(--write-out '\nHTTP %{http_code}\n')

curl "${args[@]}"
