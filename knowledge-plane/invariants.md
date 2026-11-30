# Invariants

Every change MUST keep these rules. The reviewer checks each one and cites the rule number in a FAIL verdict.

1. All API request and response payloads use strict Pydantic schema validation; invalid inputs return HTTP 422 with generic messages and zero stack traces.
2. Zero hardcoded secrets, API keys, or credentials in source code or logs; sensitive data and tokens are never logged.
3. The deterministic fictional-only guard executes before every response and before any Firestore or GCS write, failing closed on any real person, real company, or PII match.
4. python3 -m compileall -q app, pytest -q, and ruff check app tests pass 100% offline before any branch merges to factory/main.
5. Zero real production integrations (no live payment gateways, no real customer ERP/CRM connectors, no real outbound email or SMS delivery) may be added.
