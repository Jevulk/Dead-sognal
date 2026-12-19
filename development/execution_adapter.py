"""Bounded dispatch decision for the existing gameplay adapter; no arbitrary commands."""
from continuation import decide
def dispatch(queue,roadmap,status,remaining,free_budget_confirmed=False):
    if not free_budget_confirmed: return {"action":"stop","reason":"free_budget_unconfirmed"}
    if not isinstance(remaining,int) or not 1<=remaining<=3:
        return {"action":"stop","reason":"invalid_or_exhausted_budget"}
    reason=decide(queue,roadmap,status,remaining)
    return {"action":"gameplay_batch" if reason=="continue" else "stop","reason":reason}
