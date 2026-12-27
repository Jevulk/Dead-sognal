# Prototype recovery panel repair — batch 14 — 2026-12-26

Baseline develop 99b30efe5f14023b9a623f1839607768e528276f. Exact fire-reset candidate mobile 52039716929, preflight 52039716948, canon 52039716966 and Command Center 52039716945 all passed. The scoped fire-reset task is verified, not released.

## Issue and repair

After a fatal existing HAVEN attack, Jack cannot move or act; the recovery action is displayed in the field pack. Closing that panel hides the recovery action while the game remains incapacitated (the pack may be reopened). Baseline actual functions reproduced this. This is a recovery usability defect, not a new mission/failure policy.

While dead, the existing panel remains in field-pack mode with the close action hidden; even programmatic close is guarded. The existing recovery action and checkpoint behavior are unchanged. Normal pack/map behavior resumes after recovery. No geography, story, weapons or combat tuning changes.

## Verification and trace

- Independent isolated actual-function test failed on baseline and passed on candidate: fatal attack, blocked close, blocked map switch, recovery and ordinary close. Uses stubbed DOM and geometry.
- Mobile Playwright regression exercises actual death/recovery and visible controls. Existing workflow runs the independent regression before full browser suite. Exact candidate CI pending; physical iPhone acceptance not claimed.
- Status, backlog, canon trace and generated Command Center source refreshed. No campaign requirement promoted; 589 requirements remain blocked/draft. Private live publication not reverified; production v0.3.0 unchanged.
- Existing no-spend constraints; no new runner admission. Mission 19 held; sponsorship separate.

Next: exact candidate CI, then proceed with scoped approved defects or repair any failures rather than weakening tests.
