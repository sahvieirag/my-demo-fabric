# Contracts

Contracts are the source of truth for the L2 contract checks that the evaluation team runs. Change a contract in the
same work item as the code that implements it.

## Contract files

- None yet. Add OpenAPI, protobuf, or GraphQL files to this directory.

## Endpoints under contract

- `GET /health`
- `GET /api/v1/industries`
- `POST /api/v1/demos`
- `GET /api/v1/demos`
- `GET /api/v1/demos/{id}`

## Contract invariants

- POST /api/v1/demos validates payloads with Pydantic and returns demo_id, industry, fictional_company, non-empty scenario_steps, and synthetic_only == true
- Invalid payloads return HTTP 422 with generic client-safe error messages and zero stack traces
