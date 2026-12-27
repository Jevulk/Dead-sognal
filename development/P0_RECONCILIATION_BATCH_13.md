# Prototype input gesture reset repair — batch 13 — 2026-12-26

Baseline develop 1649103440d70b2afce1159bbe374b03ab70754b. All four exact baseline CI checks passed: mobile 52039195337 (including independent radio Node check), workflow preflight 52039195388, canon 52039195389, Command Center 52039195454. Radio completion repair marked verified at exact commit, not released.

## Defect and scope
Existing resetInputs stops active fire and clears movement/other gesture history but leaves fireTap history. A tap shortly after opening/closing a panel or other input reset can be incorrectly interpreted as a reload belonging to a pre-reset tap. This contradicts the standing quality standard and existing input lifecycle. Baseline actual input handlers reproduced incorrect one shot plus one reload rather than two separate shots.

## Repair and validation
- Clear only fireTap, fireHeld and fireDragged in resetInputs after stopFire. Normal uninterrupted pointerup/stopFire behavior intentionally unchanged; existing reload gesture timing and ammunition rules unchanged.
- Independent Node test runs actual resetInputs, stopFire and fire pointer handlers using deterministic timing; DOM and weapon effects are stubbed. Baseline failed and candidate passed three cases: fresh tap after reset, normal double tap, new double tap after reset. Prior radio two independent cases also pass.
- Added mobile browser regression exercising existing panel open/close and actual fire pointer handler logic and ammo results. Not physical touch or iPhone evidence. Existing mobile workflow runs both Node checks before Playwright; full exact candidate browser gate pending.
- 88 Python local tests passed, requirements structural errors zero. Campaign requirements remain 589 blocked/draft. Standing quality source and dedicated FIX-PROTOTYPE-FIRE-RESET work item link this scoped repair; no new engine or runner assignment. 
- Command Center source and status refreshed; private published view not reverified. Production v0.3.0 unchanged. No mission design, geography, artwork, narrative, combat tuning, sponsorship or release change. No additional spending.

Next: verify candidate exact-sha mobile CI, then select a further reproducible approved prototype defect. If failed, diagnose without weakening tests. Mission 19 remains on hold.
