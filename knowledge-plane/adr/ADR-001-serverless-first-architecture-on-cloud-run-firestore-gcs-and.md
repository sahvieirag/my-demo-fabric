# ADR-001: Serverless-first architecture on Cloud Run, Firestore, GCS, and Vertex AI Gemini

- **Status:** Accepted
- **Requirements:** REQ-001, REQ-002
- **Work items:** —
- **Migrations:** —

## Context

The demo factory must stay low-cost, zero-ops, and fast to deploy without managing provisioned SQL or Spanner databases.

## Decision

Run the FastAPI service and web UI on Cloud Run, store demo catalog and sessions in Firestore, store exported synthetic bundles in GCS, and invoke recent Gemini models through Vertex AI using Workload Identity.

## Consequences

Zero idle database cost, simple IAM scoping, and clean portability to GKE + Cloud Run environments.
