"""Validate canon synchronization without conflating approval and implementation."""
import json
import subprocess
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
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
    for decision in trace["decisions"]:
        for key in decision.get("requirement_ids", []):
            if key not in ids:
                errors.append("Unresolved decision requirement: " + key)
    for artifact in manifest["artifacts"]:
        if artifact["status"] not in ("verified", "unaffected") or not artifact.get("evidence"):
            pending.append(artifact["id"])
    for term in manifest["canonical_terms"]:
        for path in (master, root / manifest["requirements"]):
            for obsolete in term["obsolete"]:
                if obsolete.casefold() in path.read_text().casefold():
                    errors.append("Obsolete terminology in " + str(path))
    ready = not errors and not pending
    if manifest["gate_status"] == "closed" and not ready:
        errors.append("Invalid gate closure")
    return {"ready": ready, "errors": errors, "pending": pending}
if __name__ == "__main__":
    result = report()
    print(json.dumps(result, indent=2))
    sys.exit(1 if result["errors"] or ("--require-ready" in sys.argv and not result["ready"]) else 0)
