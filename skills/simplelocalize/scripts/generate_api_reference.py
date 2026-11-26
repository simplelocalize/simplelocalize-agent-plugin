#!/usr/bin/env python3
"""Generate references/rest-api-endpoints.md from the SimpleLocalize OpenAPI spec.

Usage:
    python3 scripts/generate_api_reference.py                # use assets/openapi.json
    python3 scripts/generate_api_reference.py --fetch        # download a fresh spec first

The generated file is a condensed, agent-readable endpoint reference: every operation
with its auth scheme, parameters, enums, request body fields and success payload shape.
Boilerplate error responses (400/402/403/404/409/429/500 -> ApiError) are omitted.
"""

import argparse
import json
import os
import sys
import urllib.request

SPEC_URL = "https://api.simplelocalize.io/openapi/docs"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC_PATH = os.path.join(ROOT, "assets", "openapi.json")
OUT_PATH = os.path.join(ROOT, "references", "rest-api-endpoints.md")

METHODS = ("get", "post", "put", "patch", "delete")
# Header params that only restate the auth scheme -- documented once, not per operation.
NOISE_HEADERS = {"x-simplelocalize-token", "authorization"}


def fetch_spec() -> None:
    with urllib.request.urlopen(SPEC_URL, timeout=60) as response:
        data = response.read()
    json.loads(data)  # fail loudly on a malformed download
    with open(SPEC_PATH, "wb") as handle:
        handle.write(data)


def load_spec() -> dict:
    with open(SPEC_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def resolve(spec: dict, node):
    """Follow a single $ref hop."""
    if isinstance(node, dict) and "$ref" in node:
        target = spec
        for part in node["$ref"].lstrip("#/").split("/"):
            target = target.get(part, {})
        return target
    return node


def type_of(schema: dict) -> str:
    if not schema:
        return "any"
    if "enum" in schema:
        values = [v for v in schema["enum"] if v != ""]
        return "enum: " + ", ".join(f"`{v}`" for v in values)
    kind = schema.get("type", "any")
    if kind == "array":
        return f"array of {type_of(schema.get('items', {}))}"
    return kind


def constraints_of(schema: dict) -> str:
    bits = []
    if schema.get("default") not in (None, ""):
        bits.append(f"default `{schema['default']}`")
    for key, label in (("minimum", "min"), ("maximum", "max"),
                       ("minLength", "minLength"), ("maxLength", "maxLength")):
        value = schema.get(key)
        # The spec carries Integer.MAX_VALUE as a meaningless upper bound.
        if value is not None and value != 2147483647:
            bits.append(f"{label} {value}")
    return ", ".join(bits)


def render_params(spec: dict, params: list) -> list:
    lines = []
    for raw in params:
        param = resolve(spec, raw)
        name = param.get("name", "")
        if name.lower() in NOISE_HEADERS:
            continue
        schema = resolve(spec, param.get("schema", {}))
        required = "**required**" if param.get("required") else "optional"
        pieces = [f"`{name}` ({param.get('in', '?')}, {required}) — {type_of(schema)}"]
        limits = constraints_of(schema)
        if limits:
            pieces.append(f"[{limits}]")
        description = (param.get("description") or schema.get("description") or "").strip()
        if description:
            pieces.append(f"— {description}")
        lines.append("  - " + " ".join(pieces))
    return lines


def render_object(spec: dict, schema: dict, indent: str = "  ") -> list:
    schema = resolve(spec, schema)
    properties = schema.get("properties", {})
    required = set(schema.get("required", []))
    lines = []
    for name, raw in properties.items():
        prop = resolve(spec, raw)
        flag = "**required**" if name in required else "optional"
        pieces = [f"{indent}- `{name}` ({flag}) — {type_of(prop)}"]
        limits = constraints_of(prop)
        if limits:
            pieces.append(f"[{limits}]")
        description = (prop.get("description") or "").strip()
        if description:
            pieces.append(f"— {description}")
        lines.append(" ".join(pieces))
    return lines


def success_shape(spec: dict, responses: dict) -> list:
    """Describe the 2xx payload. Every endpoint wraps data in {msg, status, data}."""
    ok = responses.get("200") or responses.get("201")
    if not ok:
        return []
    content = ok.get("content", {})
    media = content.get("application/json") or next(iter(content.values()), {})
    schema = resolve(spec, media.get("schema", {}))
    data = schema.get("properties", {}).get("data")
    if data is None:
        return []
    data = resolve(spec, data)
    if data.get("type") == "array":
        items = resolve(spec, data.get("items", {}))
        lines = ["  Response `data`: array of objects"]
        lines += ["  " + line for line in render_object(spec, items, "  ")]
        return lines
    lines = ["  Response `data`: object"]
    lines += ["  " + line for line in render_object(spec, data, "  ")]
    return lines


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", action="store_true", help="download a fresh spec first")
    args = parser.parse_args()

    if args.fetch:
        fetch_spec()

    spec = load_spec()
    version = spec.get("info", {}).get("version", "unknown")

    # Group operations by tag, preserving the spec's own tag order.
    by_tag = {}
    for path, operations in spec.get("paths", {}).items():
        for method, operation in operations.items():
            if method not in METHODS:
                continue
            tags = operation.get("tags") or ["Other"]
            by_tag.setdefault(tags[0].strip(), []).append((path, method, operation))

    tag_order = [t["name"].strip() for t in spec.get("tags", [])]
    tag_descriptions = {t["name"].strip(): t.get("description", "") for t in spec.get("tags", [])}
    ordered = [t for t in tag_order if t in by_tag] + \
              [t for t in sorted(by_tag) if t not in tag_order]

    out = [
        "# SimpleLocalize REST API — endpoint reference",
        "",
        "Generated from the official OpenAPI spec — do not edit by hand.",
        "Regenerate with `python3 scripts/generate_api_reference.py --fetch`.",
        "",
        f"- Spec version: `{version}`",
        f"- Source: {SPEC_URL} (Swagger UI: https://api.simplelocalize.io/openapi/ui)",
        f"- Base URL: `{spec.get('servers', [{}])[0].get('url', 'https://api.simplelocalize.io')}`",
        "",
        "Auth schemes (see `references/rest-api.md` for details):",
    ]
    for name, scheme in spec.get("components", {}).get("securitySchemes", {}).items():
        out.append(f"- **{name}** — `{scheme.get('name')}` header")
    out += [
        "",
        "Every response is wrapped as `{\"msg\": ..., \"status\": ..., \"data\": ...}`.",
        "Error responses (400, 402, 403, 404, 409, 429, 500) all return the `ApiError` shape",
        "and are omitted below.",
        "",
    ]

    for tag in ordered:
        out.append(f"## {tag}")
        if tag_descriptions.get(tag):
            out.append("")
            out.append(tag_descriptions[tag])
        out.append("")
        for path, method, operation in sorted(by_tag[tag], key=lambda x: (x[0], x[1])):
            summary = operation.get("summary") or operation.get("operationId") or ""
            out.append(f"### `{method.upper()} {path}`")
            out.append("")
            if summary:
                out.append(f"{summary}.")
            description = (operation.get("description") or "").strip()
            if description and description != summary:
                out.append("")
                out.append(description)
            out.append("")

            security = operation.get("security") or []
            names = [key for entry in security for key in entry]
            if names:
                out.append(f"- Auth: {', '.join(names)}")

            params = render_params(spec, operation.get("parameters", []))
            if params:
                out.append("- Parameters:")
                out += params

            body = operation.get("requestBody")
            if body:
                body = resolve(spec, body)
                content = body.get("content", {})
                if "multipart/form-data" in content:
                    out.append("- Request body: `multipart/form-data`, field `file` (binary)")
                else:
                    media = content.get("application/json") or next(iter(content.values()), {})
                    fields = render_object(spec, media.get("schema", {}))
                    if fields:
                        out.append("- Request body (`application/json`):")
                        out += fields

            out += success_shape(spec, operation.get("responses", {}))

            docs = operation.get("externalDocs", {}).get("url")
            if docs:
                out.append(f"- Guide: {docs}")
            out.append("")

    with open(OUT_PATH, "w", encoding="utf-8") as handle:
        handle.write("\n".join(out).rstrip() + "\n")

    operations = sum(len(v) for v in by_tag.values())
    print(f"Wrote {OUT_PATH} ({operations} operations, {len(ordered)} tags, spec {version})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
