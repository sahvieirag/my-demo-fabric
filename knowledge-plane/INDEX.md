# My Scion Fabric knowledge plane

Read this index before you plan, implement, review, or deploy any work item. Open files through the paths in this
index; never guess a file name (L4). Cite requirement IDs (`REQ-NNN`) and decision IDs (`ADR-NNN`) in work items,
commits, reviews, and evaluation results.

## Where to look

| When you need to | Read |
|---|---|
| Know what to build and how it's accepted | [product/requirements.md](product/requirements.md) |
| Know why the system is built this way | [Decisions](#decisions) |
| Check an API or data contract | [contracts/README.md](contracts/README.md) |
| Review a change | [invariants.md](invariants.md) |
| Understand a domain term | [glossary.md](glossary.md) |
| Follow a project-specific procedure | [playbooks/README.md](playbooks/README.md) |
| Know what is live right now | [state/LIVE.md](state/LIVE.md) |
| Find the backlog | GitHub issues in `sahvieirag/my-demo-fabric` (`status:*` labels) |

## Learned sources

These files existed in the repository before the factory started. They stay where they are; this index links to them.

- None. Every entry in this knowledge plane came from the bootstrap interview.

## Decisions

| ADR | Title | Status | Requirements |
|---|---|---|---|
| [ADR-001](adr/ADR-001-serverless-first-architecture-on-cloud-run-firestore-gcs-and.md) | Serverless-first architecture on Cloud Run, Firestore, GCS, and Vertex AI Gemini | Accepted | REQ-001, REQ-002 |
| [ADR-002](adr/ADR-002-single-project-gke-delta-orchestration-with-cross-family-ver.md) | Single-project GKE delta orchestration with cross-family verification | Accepted | REQ-001, REQ-003 |

## Keep this knowledge plane healthy

- Run `python3 knowledge-plane/kp-check.py` after you change any file here. It fails on broken links, unknown
  `REQ-`/`ADR-` IDs, asymmetric ADR supersession links, and stale superseded constants in `value-registry.json`.
- Add a decision with [adr/_template.md](adr/_template.md), and add a row to the table above. When a new ADR supersedes
  an existing one, list the old ID in `Supersedes:` and mark the old ADR `Status: Superseded by ADR-MMM`.
- Pin canonical numeric or string thresholds in optional `value-registry.json` (`id`, `current`, `superseded`) when
  evolving requirements so `kp-check.py` rejects stale oracle values across active docs and agent instructions.
- Don't put live state in this file. Only the deployer writes [state/LIVE.md](state/LIVE.md).
- Don't put evaluation golden datasets here. They belong to the evaluation team.
