# Requirements

Mission: Provide a web interface and API to generate, list, and run interactive multi-industry customer demonstration scenarios powered by recent Gemini models on Vertex AI, using strictly fictional people, companies, and synthetic data.

Non-goals:

- Never build production features beyond demonstration scenarios (no live customer ERP/CRM integrations, real payments, or real outbound email/messaging).
- Never use real people, real company names, real logos, or real PII (all demo personas, brands, and datasets must be 100% synthetic and fictional).

Each requirement has a stable ID. Never renumber an ID; mark it `Withdrawn` instead.

## REQ-001: FastAPI health, multi-industry catalog, and secure Cloud Run packaging

Expose a healthy FastAPI service with an industry catalog endpoint and a least-privilege non-root container image ready for Cloud Run.

### Acceptance criteria

- [ ] GET /health returns HTTP 200 with JSON status == "ok" and revision metadata
- [ ] GET /api/v1/industries returns at least 4 synthetic industry templates (retail, healthcare, finance, logistics)
- [ ] Multi-stage non-root Dockerfile listens on port 8080 with zero hardcoded secrets

### Work items

- Wave 1.1: FastAPI service skeleton, GET /health, and industry catalog endpoint
- Wave 1.3: Non-root Cloud Run Dockerfile and deployment config for my-scion-fabric-serving

## REQ-002: Gemini-powered demo generation with serverless persistence and GCS export

Generate structured multi-industry demo scenarios using recent Gemini models on Vertex AI, persist them in Firestore, and export synthetic bundles to GCS.

### Acceptance criteria

- [ ] POST /api/v1/demos validates payloads with Pydantic, generates structured demo scenarios via Vertex AI Gemini, and persists to Firestore
- [ ] GET /api/v1/demos and GET /api/v1/demos/{id} return persisted synthetic scenarios
- [ ] POST /api/v1/demos/{id}/export writes a synthetic JSON/Markdown bundle to GCS without PII

### Work items

- Wave 1.2: Vertex AI Gemini demo generator with fictional-only guardrail and Firestore persistence
- Wave 2.2: Synthetic demo export to GCS via POST /api/v1/demos/{id}/export

## REQ-003: Strict fictional-only and synthetic data compliance

Enforce a deterministic fail-closed guard ensuring no demo scenario ever contains real people, real companies, real brands, or real PII.

### Acceptance criteria

- [ ] Deterministic guard runs before every API response and before any Firestore or GCS write
- [ ] Any detected real company name, real public figure, or PII pattern is rejected or regenerated (fail-closed) and verified by automated tests

### Work items

- Wave 1.2: Vertex AI Gemini demo generator with fictional-only guardrail and Firestore persistence

## REQ-004: Interactive multi-industry Demo Studio web interface

Provide a clean web interface at / to select an industry, generate new demos, inspect fictional personas and scenario steps, and browse or export saved demos.

### Acceptance criteria

- [ ] Web UI at / allows selecting an industry, invoking POST /api/v1/demos, and viewing generated fictional company, personas, and scenario steps
- [ ] UI routes and rendering pass automated offline tests via pytest -q

### Work items

- Wave 2.1: Interactive multi-industry Demo Studio Web UI at /
- Wave 2.2: Synthetic demo export to GCS via POST /api/v1/demos/{id}/export
