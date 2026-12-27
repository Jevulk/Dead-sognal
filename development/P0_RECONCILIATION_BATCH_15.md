# Prototype paused-input repair — batch 15 — 2026-12-26

Baseline develop 119b4416ed49fe73bd2e36717bea8e7510d2b290. Prior recovery-panel fix: exact mobile 52040206420, preflight 52040206318, canon 52040206321 and Command Center 52040206365 all passed. Scoped fix verified, not released.

## Issue and repair

The prototype pauses game simulation while a panel is open, before launch or while incapacitated. Movement, look and run pointer-down handlers and keyboard keydown lacked the corresponding guard. In a deterministic isolated actual-handler fixture, paused inputs latched movement/run pointers and keyboard state, changed stance and rotated the camera. This contradicts the no-input-drift quality standard. The panel does not cover the entire viewport; keyboard events are global.

Guard new gameplay movement/look/run/keyboard inputs in these inactive states, and reset input lifecycle on ordinary panel dismissal. The existing downed close guard, pointer release, keyup, active controls, gesture timings, checkpoint and map behavior remain intact. No new game design or control mapping. This does not claim hardware-level held-input behavior or physical iPhone acceptance.

## Verification and trace

- Independent actual-handler test failed on exact baseline and passes on candidate: paused, prelaunch, downed and fresh active input. DOM/keyboard events stubbed.
- Added browser regression for paused versus active input; existing browser workflow runs independent checks before Playwright. Full exact candidate browser gate pending.
- Previous radio, fire reset and recovery panel independent checks passed; local Python and requirement structural checks run before commit.
- Status, backlog, canon trace and generated Command Center source refreshed. Campaign 589 blocked/draft unchanged. Live private publication not reverified and production v0.3.0 unchanged.
- No spending, no new runner admission, no geography, mission, combat, artwork or sponsorship changes. Mission 19 remains held.

Next: verify exact candidate workflow runs, then address any failure or next highest-priority reproducible approved defect.
