# Requirements

Mission: Provide a web interface and API to generate, list, and run interactive multi-industry customer demonstration scenarios powered by recent Gemini models on Vertex AI, using strictly fictional people, companies, and synthetic data.

Non-goals:

- Never build production features beyond demonstration scenarios (no live customer ERP/CRM integrations, real payments, or real outbound email/messaging).
- Never use real people, real company names, real logos, or real PII (all demo personas, brands, and datasets must be 100% synthetic and fictional).

Each requirement has a stable ID. Never renumber an ID; mark it `Withdrawn` instead.

## REQ-001: FastAPI health, multi-industry catalog, and secure Cloud Run packaging

Expose a healthy FastAPI service with an industry catalog endpoint and a least-privilege non-root container image ready for Cloud Run.

### Acceptance criteria

- [x] GET /health returns HTTP 200 with JSON status == "ok" and revision metadata
- [x] GET /api/v1/industries returns at least 4 synthetic industry templates (retail, healthcare, finance, logistics)
- [x] Multi-stage non-root Dockerfile listens on port 8080 with zero hardcoded secrets

### Work items

- Wave 1.1: FastAPI service skeleton, GET /health, and industry catalog endpoint
- Wave 1.3: Non-root Cloud Run Dockerfile and deployment config for my-scion-fabric-serving

## REQ-002: Gemini-powered demo generation with serverless persistence and GCS export

Generate structured multi-industry demo scenarios using recent Gemini models on Vertex AI, persist them in Firestore, and export synthetic bundles to GCS.

### Acceptance criteria

- [x] POST /api/v1/demos validates payloads with Pydantic, generates structured demo scenarios via Vertex AI Gemini, and persists to Firestore
- [x] GET /api/v1/demos and GET /api/v1/demos/{id} return persisted synthetic scenarios
- [x] POST /api/v1/demos/{id}/export writes a synthetic JSON/Markdown bundle to GCS without PII

### Work items

- Wave 1.2: Vertex AI Gemini demo generator with fictional-only guardrail and Firestore persistence
- Wave 2.2: Synthetic demo export to GCS via POST /api/v1/demos/{id}/export

## REQ-003: Strict fictional-only and synthetic data compliance

Enforce a deterministic fail-closed guard ensuring no demo scenario ever contains real people, real companies, real brands, or real PII.

### Acceptance criteria

- [x] Deterministic guard runs before every API response and before any Firestore or GCS write
- [x] Any detected real company name, real public figure, or PII pattern is rejected or regenerated (fail-closed) and verified by automated tests

### Work items

- Wave 1.2: Vertex AI Gemini demo generator with fictional-only guardrail and Firestore persistence

## REQ-004: Interactive multi-industry Demo Studio web interface

Provide a clean web interface at / to select an industry, generate new demos, inspect fictional personas and scenario steps, and browse or export saved demos.

### Acceptance criteria

- [x] Web UI at / allows selecting an industry, invoking POST /api/v1/demos, and viewing generated fictional company, personas, and scenario steps
- [x] UI routes and rendering pass automated offline tests via pytest -q

### Work items

- Wave 2.1: Interactive multi-industry Demo Studio Web UI at /
- Wave 2.2: Synthetic demo export to GCS via POST /api/v1/demos/{id}/export

## REQ-005: Real interactive live demonstrations per industry

Deliver working interactive live workbenches (`/demos/live/{industry}`) and simulation APIs (`/api/v1/live/{industry}/state` and `/api/v1/live/{industry}/simulate`) for every supported industry (`retail`, `healthcare`, `finance`, `logistics`, `agribusiness`, and any future vertical added by the factory), 100% synthetic and guarded fail-closed.

### Acceptance criteria

- [x] GET /api/v1/live/catalog returns all supported live industry demonstrations with `synthetic_only == true`
- [x] Each industry exposes `GET /api/v1/live/{industry}/state`, `POST /api/v1/live/{industry}/simulate`, and an interactive UI workbench at `/demos/live/{industry}`
- [x] Every response validates with strict Pydantic schemas and runs `guardrail.assert_fictional_compliance` (fail-closed) before returning
- [x] New industries or portal features added by factory agents follow this live interactive workbench standard instead of text-only scenarios

### Work items

- Wave 3.1: Interactive Live Demo Studio Hub, catalog API, and Gemini 2.5 upgrade
- Wave 3.2: Retail Live Demo — Nexus Retail Group (Demand Forecasting & Smart Inventory)
- Wave 3.3: Healthcare Live Demo — ClearPath Medical Systems (Patient Flow & Smart Scheduling)
- Wave 3.4: Finance Live Demo — Meridian Capital Partners (Fraud Detection & Portfolio Risk)
- Wave 3.5: Logistics Live Demo — SwiftRoute Solutions (Last-Mile Route & Fleet Optimizer)
- Wave 3.6: Agribusiness Live Demo — AgroVerde Horizonte (Crop Telemetry & Harvest Forecast)
