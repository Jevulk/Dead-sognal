# Core gameplay milestone: bounded delivery plan — December 26, 2026

M1 remains in progress, scope incomplete, no approval or release change. The nine current provisional scope IDs below come from release_registry.json and baseline_priority_audit.json. Exact develop 3f563e3324552cff4ebc54eb0d5ab3471494bab0 passed mobile browser gate 52040634377; this establishes the current scoped browser suite only. It does not establish all campaign requirements, full quality or physical acceptance.

| Existing scope ID | Current exact candidate evidence | Remaining milestone work |
|---|---|---|
| BASE-TRV-01 | Ladder pause/reverse/resume and full contextual descent in mobile.spec.cjs | Verify all supported ladder locations, collision/geometry and physical device, not only prototype fixture. |
| BASE-TRV-02 | Depot gate blocks until powered and restores on checkpoint | Inspect all prototype blocked routes for visible obstacles and alternate route; actual geography semantics remain unresolved. |
| BASE-MAP-01 | Undiscovered shelter markers/hints and regional-map future locations withheld | Add complete supported discovery/total negative cases; verify atlas-to-player map parity. |
| BASE-MAP-02 | Discovered shelter and regional Brookhaven markers | Audit routes/landmarks and persistent rendered state; no new geographic data without approved source. |
| BASE-SAVE-01 | Shelter restoration and gate checkpoint tests | Repaired routes and narrative transition persistence not yet implemented/verified. |
| BASE-SAVE-02 | Shelter discovery survives checkpoint, unknown shelter not revealed | Broader location coverage and narrative transitions unverified. |
| BASE-REST-01 | Shelter repair component, salvage and recovery checks | Explicit pre-collected component/accepted repair case and full mission semantics. |
| BASE-REST-02 | Map discovery gating only | Settlement tracker known-only counts not verified. |
| BASE-REST-03 | Shelter state and health recovery tests | Visible physical repair before/after and persistent geometry not verified. |

Input, combat and exploration are already identified as incomplete scope in release_registry.json. Recent scoped prototype fixes (radio checkpoint, stale fire history, recovery panel and paused input) passed exact browser gates; do not equate those with M1 acceptance.

## Sequence
1. Finish source/approval reconciliation for earliest unresolved mission, and scope the actual M1 provisional requirements into independently verifiable prototype acceptance scenarios. Do not admit 589 blocked/draft requirements wholesale.
2. Select approved, supported P0 gaps from the table (first BASE-TRV-02 route geometry inspection and BASE-REST-03 before/after evidence). Small defects should contribute to a named milestone capability rather than displace higher-value reconciliation.
3. Maintain all existing tests, exact commit CI, and a manual iPhone acceptance checklist; production promotion still separately authorized. No physical device claim or hardware purchase.
4. Keep M2 production-quality vertical slice subject to verified hardware/engine feasibility, a reconciled opening mission scope and user approval at the existing gates. No dates or feature scope invented.

Sponsorship runs independently: see sponsorship/MILESTONE_ACCEPTANCE.md. Mission 19 remains held pending reconciliation.

## Batch 17 scoped implementation evidence
BASE-REST-03: the existing prototype shelter body and coordinates are unchanged; a single installed component is rendered only from the existing shelterReady checkpoint field. Exact baseline failed the visible-object regression. Candidate passes independent isolated actual render-filter/repair/recovery cases; mobile browser test asserts actual render pixel difference and repeat/recovery equality. This is a provisional proxy visual, not final approved shelter artwork, campaign restoration acceptance, or a new geographic decision. Exact candidate mobile gate is pending.

## Batch 18 bounded verification
- BASE-REST-03: exact develop 02aa62a5af69c7c2a605726b45cab9f012465058 passed mobile gate 52042781450, including render pixel and recovery evidence. Physical iPhone, production art and campaign requirements still open.
- BASE-TRV-02: actual source ground-grid search reaches cabinet and gate before power, cannot reach radio while locked, can reach radio after unlock, and cannot after restoring locked state. All 40 open-state solid walls match rendered geometry. Four world-edge hard limits have no matching physical obstacle in sampled locations; do not invent atlas geometry to close them. Contextual routes are outside this ground search.
- BASE-REST-01: added scoped browser case for salvage before shelter discovery; does not establish full quest acceptance. New browser tests awaiting exact candidate CI. Game source and atlas unchanged, 589 draft requirements remain blocked from broad admission.

## Batch 19
Exact mobile run 52043992074 failed on the landscape WebKit depot test's context teardown (110 other passes; portrait/Android gate tests and all three precollected component checks passed). Scoped test fixture workload reduction only, exact rerun required. M01 existing A1 source corroborates six object anchors; two placements and all twelve campaign acceptance executions remain open. See M01_SOURCE_ANCHORS.md. Live tracker revision 26143a10 independently verified.
