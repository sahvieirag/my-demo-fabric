# ADR-002: Single-project GKE delta orchestration with cross-family verification

- **Status:** Accepted
- **Requirements:** REQ-001, REQ-003
- **Work items:** —
- **Migrations:** —

## Context

The factory will be ported to GKE and needs zero-idle token burn alongside independent verification of fictional-only safety rules.

## Decision

Use heartbeat_mode delta in a single Hub project where builders push factory/issue-<N> branches, cross-family reviewers and evaluators verify invariants, and lead merges to factory/main before scaling idle pods to zero.

## Consequences

Predictable token spend, zero commit-slot contention, and independent safety auditing on every change.
