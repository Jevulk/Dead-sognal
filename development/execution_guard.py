"""Fail-closed admission for bounded, approved deterministic gameplay handlers."""
HISTORICAL = frozenset({"cache-reward", "cache-feedback"})
SUPPORTED = HISTORICAL | frozenset({
    "cache-checkpoint", "cache-discovery", "shelter-map", "shelter-restored",
    "shelter-marker", "salvage-once", "shelter-repair-cost", "salvage-checkpoint",
    "shelter-no-component", "shelter-recovery", "shelter-reuse", "salvage-active-guard",
})
MAX_PENDING = 2

def status_blocked(status):
    return (status.get("execution", {}).get("state") == "blocked"
            or status.get("candidate", {}).get("verification") == "failed")

def validate_queue(queue, roadmap, supported=SUPPORTED):
    """Return errors, never mutate. Historical passed entries are not new approval."""
    errors = []
    if not isinstance(queue, list) or not isinstance(roadmap, list):
        return ["invalid queue or roadmap"]
    if any(not isinstance(t, dict) or not isinstance(t.get("id"), str)
           or not t["id"] for t in queue + roadmap):
        return ["invalid assignment record"]
    approved = {t["id"]: t for t in roadmap}
    assigned = {t["id"]: t for t in queue}
    if len(approved) != len(roadmap) or len(assigned) != len(queue):
        errors.append("duplicate assignment ID")
    done = {t["id"] for t in queue if t.get("state") == "passed"}
    if sum(t.get("state") == "pending" for t in queue) > MAX_PENDING:
        errors.append("pending batch exceeds limit")
    for t in roadmap:
        i = t["id"]
        deps = t.get("requires")
        if (i not in supported or i in HISTORICAL
            or type(t.get("priority")) is not int
            or not isinstance(t.get("requirement"), str) or not t["requirement"].strip()
            or not isinstance(deps, list)
            or any(not isinstance(d, str) or d not in approved.keys() | HISTORICAL or d == i for d in deps)):
            errors.append(f"invalid approved roadmap entry: {i}")
    # Detect cycles in the approved dependency graph, including already completed rows.
    visited, visiting = set(), set()
    def visit(i):
        if i in visiting: return False
        if i in visited or i not in approved: return True
        visiting.add(i)
        deps = approved[i].get("requires")
        if not isinstance(deps, list): return False
        if not all(isinstance(d, str) and visit(d) for d in deps): return False
        visiting.remove(i)
        visited.add(i)
        return True
    if not errors and not all(visit(i) for i in approved):
        errors.append("roadmap dependency cycle")
    for t in queue:
        i, state = t["id"], t.get("state")
        if state not in ("pending", "passed") or i not in supported:
            errors.append(f"invalid or unsupported queue entry: {i}")
        elif state == "passed":
            if i not in approved and i not in HISTORICAL:
                errors.append(f"unapproved passed entry: {i}")
        elif i not in approved or i in HISTORICAL:
            errors.append(f"unapproved pending entry: {i}")
        else:
            expected = approved[i]
            if {k:v for k,v in t.items() if k != "state"} != expected:
                errors.append(f"pending entry differs from approved roadmap: {i}")
            deps = expected.get("requires")
            if not isinstance(deps, list) or any(not isinstance(d, str) or d not in done for d in deps):
                errors.append(f"pending dependency not passed: {i}")
    return errors
