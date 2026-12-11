<p align="center">
  <img src="assets/logo.png" alt="Lost in the Waiting Room logo" width="220" />
</p>

<h1 align="center">Lost in the Waiting Room</h1>

<p align="center"><em>The appointment is booked. Is the clinic ready?</em></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="MIT License" /></a>
  <a href="https://github.com/himanshu5trpth/lost-in-the-waiting-room/releases"><img src="https://img.shields.io/badge/Version-0.1.0-teal.svg" alt="Version 0.1.0" /></a>
  <a href="https://github.com/himanshu5trpth/lost-in-the-waiting-room/actions/workflows/ci.yml"><img src="https://github.com/himanshu5trpth/lost-in-the-waiting-room/actions/workflows/ci.yml/badge.svg" alt="CI Status" /></a>
  <a href="#install-and-quick-start"><img src="https://img.shields.io/badge/Platforms-Claude%20%7C%20Antigravity%20%7C%20ChatGPT%20%2F%20Codex%20%7C%20CLI-6366f1.svg" alt="Supported Platforms" /></a>
</p>

---

Making sure the ASL interpreter is actually confirmed before the patient checks in at 8:00 AM.

**Lost in the Waiting Room** (`ready` / `/ready`) is an independent neurosymbolic clinical-workflow plugin built for **Clinic operations, accessibility coordinators, scheduling teams**. It builds a tenant-isolated knowledge graph, role-labelled hypergraph, and acyclic dependency DAG over synthetic or authorized read-only workflow records, then enforces a deterministic metacognitive gate (`draft_gate`) that refuses to guess when evidence is missing, stale, or conflicting.

> [!IMPORTANT]
> **Intended Use & Safety Boundary:** Version `0.1.0` runs on synthetic fixtures and operates strictly as a **read-only or internal draft-only** evidence organizer. It never writes to an EHR, never diagnoses or triages patients, and never replaces institutional clinical safety pathways.

---

## Why it matters and who benefits

- **Clinicians & care teams:** Inspect exact source spans, timestamps, and explicit `unknown` states on one screen without extra popups.
- **Clinical informatics & IT teams:** Validate tenant isolation, idempotent replay, JSON-LD provenance, and SHACL constraints locally with zero external network calls.
- **Researchers & students:** Run reproducible ablation baselines comparing typed hypergraphs and abstention gates against flat summaries.

---

## How it works

<p align="center">
  <img src="assets/overview.png" alt="Lost in the Waiting Room Quick Overview" width="100%" />
</p>

---

## Install and quick start

### Claude

```bash
claude plugin marketplace add himanshu5trpth/lost-in-the-waiting-room
claude plugin install lost-in-the-waiting-room@himanshu5trpth
```

### Antigravity

```bash
git clone https://github.com/himanshu5trpth/lost-in-the-waiting-room.git ~/.gemini/skills/lost-in-the-waiting-room
```

Or add the repository directly in the **Antigravity** Plugins Manager using `.agents/plugins/marketplace.json`.

### ChatGPT / Codex

```bash
git clone https://github.com/himanshu5trpth/lost-in-the-waiting-room.git
codex --skill ./lost-in-the-waiting-room/skills/ready/SKILL.md
```

### Direct ZIP / Python CLI

```bash
git clone https://github.com/himanshu5trpth/lost-in-the-waiting-room.git
cd lost-in-the-waiting-room
python skills/ready/scripts/ready.py --help
python skills/ready/scripts/ready.py scan --fixture fixtures/tomorrow_clinic.json --verbose
```

### Commands & options

| Terminal command | Slash command | Purpose |
|---|---|---|
| `ready scan` | `/ready scan` | Run `scan` workflow projection and gate check |
| `ready explain` | `/ready explain` | Run `explain` workflow projection and gate check |
| `ready conflicts` | `/ready conflicts` | Run `conflicts` workflow projection and gate check |
| `ready simulate` | `/ready simulate` | Run `simulate` workflow projection and gate check |
| `ready export` | `/ready export` | Run `export` workflow projection and gate check |

Supported flags: `--help`, `--version`, `--config <file>`, `--output <file>`, `--format <table|json|jsonld|markdown>`, `--verbose`, `--dry-run`.

---

## Live synthetic walkthrough

<p align="center">
  <img src="assets/walkthrough.gif" alt="Lost in the Waiting Room real CLI walkthrough" width="100%" />
</p>

---

## Detailed workflow and architecture

<p align="center">
  <img src="assets/architecture.png" alt="Lost in the Waiting Room Full Component Architecture" width="100%" />
</p>

1. **Scoped intake & hashing (`evidence_store.py`):** Every record requires a matching `tenant_id`, gets a canonical SHA-256 hash, preserves distinct effective vs. recorded vs. ingested UTC timestamps, and neutralizes embedded instruction text.
2. **Neurosymbolic representation (`neurosymbolic.py`):** Facts populate a typed Knowledge Graph, multi-participant context is preserved in a `QualifiedRelation` hypergraph, and prerequisites sit inside an acyclic `WorkflowDAG`.
3. **Metacognitive abstention (`draft_gate`):** Missing feeds map to `unknown` (`not_observed` only when declared scope is complete). Conflicts route to `review`. Unauthorized or cross-tenant inputs trigger `block`.
4. **Portable semantic export (`ontology_io.py`):** Serializes graphs to JSON-LD 1.1 using a fixed local `@context` (`ontology/context.jsonld`) and verifies structural invariants (`ontology/shapes.ttl`).

---

## Documentation & evaluation

- [Intended Use & Boundaries](docs/INTENDED_USE.md)
- [Ontology & Cardinality](docs/ONTOLOGY.md)
- [Safety Case & Hazard Register](docs/SAFETY_CASE.md)
- [FHIR & EHR Integration Matrix](docs/INTEGRATION.md)
- [Scientific Evaluation & Ablation Plan](docs/EVALUATION.md)
- [Worked Input/Output Examples](skills/ready/references/worked-examples.md)

## License

MIT License — Copyright (c) 2026 Himanshu Tripathi. See [LICENSE](LICENSE).
