"""Domain engine for Lost in the Waiting Room (ready)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from evidence_store import EvidenceStore, SourceRecord, TenantIsolationError
from neurosymbolic import (
    GateDecision,
    GateInput,
    KGNode,
    KnowledgeHyperGraph,
    QualifiedRelation,
    WorkflowDAG,
    check_required_event,
    draft_gate,
    sanitize_untrusted_text,
)
from ontology_io import export_jsonld, validate_graph_shapes

SKILL_NAME = 'Lost in the Waiting Room'
SKILL_SLUG = 'lost-in-the-waiting-room'
ALIAS = 'ready'
VERSION = "0.1.0"
QUIP = 'Making sure the ASL interpreter is actually confirmed before the patient checks in at 8:00 AM.'


def run_workflow(
    data: Dict[str, Any],
    subcommand: str = 'scan',
    dry_run: bool = False,
    config: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    tenant_id = str(data.get("tenant_id") or (config or {}).get("tenant_id") or "")
    subject_id = str(data.get("subject_id") or "")
    policy_version = data.get("policy_version")
    feed_current = bool(data.get("feed_current", False))
    scope_complete = bool(data.get("scope_complete", False))

    if not tenant_id:
        raise TenantIsolationError("Missing tenant_id; cross-tenant guard blocked execution.")

    store = EvidenceStore(tenant_id=tenant_id)
    graph = KnowledgeHyperGraph(tenant_id=tenant_id)
    dag = WorkflowDAG()

    appts = data.get("appointments", [])
    findings = []
    resource_slots = {}
    unresolved = False
    for a in appts:
        aid = a["id"]
        need = a.get("explicit_need")
        res = a.get("resource_id")
        slot = a["slot"]
        graph.add_node(KGNode(aid, "AppointmentReadiness", f"{aid} ({slot})", {"need": need or "unknown"}))
        if need is None:
            unresolved = True
            findings.append({"kind": "unknown_preference", "status": "unknown", "item": aid, "detail": "Accommodation preference not recorded; request clarification (never infer from name or demographics).", "owner": "front-desk"})
        elif not a.get("confirmed") or not res:
            unresolved = True
            findings.append({"kind": "missing_confirmation", "status": "not_observed", "item": aid, "detail": f"Requested '{need}' lacks confirmed resource reservation; visit remains booked.", "owner": "accessibility-coord"})
        else:
            key = (res, slot)
            if key in resource_slots:
                unresolved = True
                findings.append({"kind": "resource_overlap", "status": "conflicting", "item": aid, "detail": f"Resource {res} double-booked at {slot} with {resource_slots[key]}.", "owner": "accessibility-coord"})
            else:
                resource_slots[key] = aid
                findings.append({"kind": "ready", "status": "observed", "item": aid, "detail": f"'{need}' confirmed with {res} at {slot}.", "owner": "none"})
        graph.add_hyperedge(QualifiedRelation(f"acc-{aid}", "ReadinessRequirement", {"appointment": aid, "need": need or "unknown", "resource": res or "unassigned"}, (aid,), "accessibility", str(policy_version or "v1"), "observed" if a.get("confirmed") else "unknown"))

    decision = draft_gate(GateInput(
        tenant_matches=True,
        subject_verified=bool(subject_id),
        authorized=True,
        source_current=feed_current,
        evidence_complete=scope_complete and not unresolved,
        conflict_present=unresolved,
        policy_version_known=bool(policy_version),
    ))

    repo_root = Path(__file__).resolve().parents[3]
    ctx_path = repo_root / "ontology" / "context.jsonld"
    if not ctx_path.exists():
        ctx_path = Path(__file__).resolve().parents[1] / "assets" / "context.jsonld"
    jsonld = export_jsonld(graph, ctx_path)
    shape_errors = validate_graph_shapes(jsonld)
    if shape_errors:
        decision = GateDecision.REVIEW

    return {
        "skill": SKILL_NAME,
        "slug": SKILL_SLUG,
        "alias": ALIAS,
        "version": VERSION,
        "subcommand": subcommand,
        "dry_run": dry_run,
        "tenant_id": tenant_id,
        "subject_id": subject_id,
        "decision": decision.value,
        "feed_current": feed_current,
        "scope_complete": scope_complete,
        "findings": findings,
        "shape_errors": shape_errors,
        "record_count": len(store.all_records()),
        "node_count": len(graph.nodes),
        "hyperedge_count": len(graph.hyperedges),
        "jsonld": jsonld,
    }
