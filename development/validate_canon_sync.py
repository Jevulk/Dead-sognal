"""Validate canon synchronization without conflating approval and implementation."""
import json
import subprocess
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
def validate_revisions(decisions):
    errors = []
    by_id = {d["id"]: d for d in decisions if d.get("id")}
    if len(by_id) != len(decisions):
        errors.append("Missing or duplicate decision ID")
    successors = {}
    for d in decisions:
        previous = d.get("supersedes")
        if not previous:
            continue
        key = d["id"]
        if previous not in by_id or previous == key:
            errors.append("Invalid supersession: " + key)
        if previous in successors:
            errors.append("Competing revisions: " + previous)
        successors[previous] = key
        approval = d.get("revision_approval", {})
        if approval.get("status") != "approved" or not approval.get("reference") or not approval.get("approved_by_user"):
            errors.append("Missing revision approval: " + key)
        if not d.get("impact_assessment") or not d.get("affected_artifacts"):
            errors.append("Missing revision impact assessment: " + key)
        if previous in by_id and by_id[previous].get("superseded_by") != key:
            errors.append("Missing reciprocal supersession: " + key)
    for key, d in by_id.items():
        if d.get("superseded_by") and successors.get(key) != d["superseded_by"]:
            errors.append("Orphan supersession: " + key)
        seen = set()
        cursor = key
        while cursor in successors:
            if cursor in seen:
                errors.append("Supersession cycle: " + key)
                break
            seen.add(cursor)
            cursor = successors[cursor]
    return errors

REQUIRED_ARTIFACTS = frozenset("master requirements storyline missions dialogue characters atlas game_map gameplay_controls art_audio marketing_pitch sponsorship engineering tests command_center".split())

def validate_artifacts(artifacts):
    errors, pending = [], []
    ids = [a.get("id") for a in artifacts]
    if len(ids) != len(set(ids)):
        errors.append("Duplicate artifact IDs")
    for key in sorted(REQUIRED_ARTIFACTS - set(ids)):
        errors.append("Missing required artifact: " + key)
    for artifact in artifacts:
        key = artifact.get("id")
        status = artifact.get("status")
        evidence = artifact.get("evidence")
        if not key or status not in ("pending", "verified", "unaffected"):
            errors.append("Invalid artifact identity or status: " + str(key))
        if status in ("verified", "unaffected"):
            if not isinstance(evidence, dict) or not evidence or evidence.get("remaining"):
                errors.append("Incomplete closure evidence: " + str(key))
            elif not evidence.get("closure_review"):
                errors.append("Missing explicit closure review: " + str(key))
        else:
            pending.append(key)
    spatial = {a.get("id"): a for a in artifacts if a.get("id") in ("atlas", "game_map", "command_center")}
    # Closure requires a common geography revision and actual rendered/publication evidence.
    for key, artifact in spatial.items():
        if artifact.get("status") == "verified":
            evidence = artifact.get("evidence") or {}
            for field in ("geography_revision", "semantic_geography_review", "rendered_view_verification", "publication_verification"):
                if not evidence.get(field):
                    errors.append("Missing spatial closure evidence: " + key + ":" + field)
    verified = [a for a in spatial.values() if a.get("status") == "verified"]
    if len(verified) > 1 and len({(a.get("evidence") or {}).get("geography_revision") for a in verified}) != 1:
        errors.append("Spatial geography revision mismatch")
    if verified and any(a.get("status") == "pending" for a in spatial.values()):
        errors.append("Spatial closure requires atlas, game map and Command Center parity")
    return errors, pending

def validate_semantic_queue(registry, queue, registry_blob, master_text):
    """Initial review and literal matching are diagnostics, not semantic approval."""
    errors, pending = [], []
    rows = queue.get("items", [])
    by_id = {r["id"]: r for r in registry["requirements"]}
    ids = [r.get("id") for r in rows]
    if len(ids) != len(set(ids)):
        errors.append("Duplicate semantic queue IDs")
    for key in sorted(set(by_id) - set(ids)):
        errors.append("Missing semantic queue requirement: " + key)
    if queue.get("registryBlob") != registry_blob:
        pending.append("semantic_queue_revision")
    for row in rows:
        key = row.get("id")
        if key not in by_id:
            errors.append("Unknown semantic queue requirement: " + str(key))
            continue
        if row.get("canonDisposition") != "verified":
            pending.append("semantic_review:" + key)
            continue
        evidence = row.get("closureEvidence", {})
        if not isinstance(evidence, dict) or not all(evidence.get(k) for k in ("source_reference", "approval_reference", "reviewer", "downstream_review")) or evidence.get("registry_blob") != registry_blob:
            errors.append("Incomplete semantic closure evidence: " + key)
    unmatched = [key for key, row in by_id.items() if not row.get("source_clause") or row["source_clause"] not in master_text]
    return errors, pending, unmatched

def report(root=ROOT):
    folder = root / "development"
    manifest = json.loads((folder / "canon_sync_manifest.json").read_text())
    registry = json.loads((root / manifest["requirements"]).read_text())
    master = root / manifest["canonical_master"]
    errors = []
    pending = []
    blob = subprocess.check_output(["git", "hash-object", str(master)], text=True).strip()
    if registry["source_blob"] != blob:
        errors.append("Master version mismatch")
    ids = [r["id"] for r in registry["requirements"]]
    if len(ids) != len(set(ids)):
        errors.append("Duplicate requirement IDs")
    trace = json.loads((root / manifest["decision_registry"]).read_text())
    errors.extend(validate_revisions(trace["decisions"]))
    for decision in trace["decisions"]:
        for key in decision.get("requirement_ids", []):
            if key not in ids:
                errors.append("Unresolved decision requirement: " + key)
    artifact_errors, pending = validate_artifacts(manifest["artifacts"])
    errors.extend(artifact_errors)
    for term in manifest["canonical_terms"]:
        for path in (master, root / manifest["requirements"]):
            for obsolete in term["obsolete"]:
                if obsolete.casefold() in path.read_text().casefold():
                    errors.append("Obsolete terminology in " + str(path))
    queue_path = folder / "semantic_review_queue.json"
    unmatched = []
    if queue_path.exists():
        queue = json.loads(queue_path.read_text())
        registry_blob = subprocess.check_output(["git", "hash-object", str(root / manifest["requirements"])], text=True).strip()
        semantic_errors, semantic_pending, unmatched = validate_semantic_queue(registry, queue, registry_blob, master.read_text())
        errors.extend(semantic_errors)
        pending.extend(semantic_pending)
    else:
        pending.append("semantic_queue_missing")
    ready = not errors and not pending
    if manifest["gate_status"] == "closed" and not ready:
        errors.append("Invalid gate closure")
    return {"ready": ready, "errors": errors, "pending": pending, "literal_source_review": unmatched}
if __name__ == "__main__":
    result = report()
    print(json.dumps(result, indent=2))
    sys.exit(1 if result["errors"] or ("--require-ready" in sys.argv and not result["ready"]) else 0)
