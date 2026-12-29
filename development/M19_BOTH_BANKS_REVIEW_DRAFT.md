# Mission 19 Both Banks — approved purpose; draft scenes and dialogue
Date: 2026-12-29. Source baseline: develop b1e54be0ee8c03d8d1a7c8c15e53f299f9d4468d. No canonical edits, new map marks, gameplay implementation, or final cinematic authorization.

## Recovered authoritative decisions
- Mission 19, Both Banks, summer 2048, Hawthorne Dam (official location name). Mission 18 ends in spring 2047, with the Brookhaven medical corridor restored and a home return; the alliance with HAVEN is already established. Seven-year family separation continues until 2049.
- Walter's exact approved line for M19: “We kept the water moving. Never got the two banks talking again.” Preserve wording and recover original scene context before placing in the active script.
- M19 restores Hawthorne Dam before reunion, but detailed mission design is pending. Faction encounters finite, persistent changes survive, no invented mandatory Nexus or Dominion engagement, no early family reunion or location reveal.
Sources: MASTER_DESIGN_V4_SUPPLEMENT.md (RC-004, RC-015–018, seasonal chronology, settlement restoration), mission_continuity.json M18/M19, CANON_RECOVERY_M14_M18.md.

## Geography gate and discrepancy
ashford_geography.json records Hawthorne Dam (448,192) on the existing 780×520 atlas artwork frame; this is not physical geometry. Route 19 Brookhaven–Refuge–Spillway–Hawthorne Dam is provisional with empty legs. Legacy scene 17 (mapped to M19) reads Autumn while approved continuity states summer. Legacy Home/Rail/Spill/Dam sequence is not an approved mandatory route. Do not overwrite historical source or infer an active displayed mismatch without checking both map consumers. Resolve current seasonal display against summer 2048, validate actual access paths, bank relationship, dam structure, distance and scale with shared atlas/player-map model before approving geometry. No map edits here.

## Approved mission purpose (2026-12-29)
Owner: “I approve, let’s proceed. Should we also proceed with associated dialogue creation?” Approval covers a partly functional dam, reconnecting both banks and regional communication/service with Walter. Do not assume the whole dam or water flow stopped. Scene and dialogue drafting is proceeding; exact new lines and details are not yet approved. This connects M18 restoration to rebuilding communities rather than just another combat objective. Jack remains motivated by his family's absence without new unsupported clues. Exact engineering system (radio relay, local control or both), damage cause, who controls the dam, and where Walter's line occurs require design review.
1. Home transition: summer 2048, evidence wall/Rosco continuity, new objective to meet Walter (exact destination not decided).
2. Dam assessment: Walter and Jack establish what still works, why the banks are disconnected and what coordinated restoration requires. Natural environmental obstacles, approved traversal repertoire, no new geography yet.
3. Restore service through an authentic but accessible engineering puzzle: inspect, solve and restore; candidate finite encounter only if the story supports it. No new mandatory enemy or real-world engineering procedure.
4. Verify restored service from both banks and show a persistent benefit for communities/medical network. Proposed ending is human and hopeful rather than a new family revelation. Exact return, handoff and next mission not approved.
5. Define complete scene/action/dialogue, objectives and checkpoints, difficulty hints, encounter roster/detection/retreat conditions, asset and animation requirements, environmental/weather progression, atlas/Jack map agreement, post-completion world state, tests, cinematic storyboard and marketing impact before lock.

## Scene and dialogue treatment — review draft
Dialogue status at original draft: Walter's recovered CSV row 131 was previously approved verbatim. Subsequent owner lock accepts the five-scene direction and previously displayed S02 and S03 excerpt lines; other speech remains draft. Active CSV promotion and full context verification pending. Expanded treatment: [M19_DEVELOPMENT_TREATMENT.md](M19_DEVELOPMENT_TREATMENT.md); decision DEC-M19-DEPTH-20261229.

### M19-S01 — Another summer (home transition / playable)
Following the approved M18 home return, fade across the elapsed seasons to summer 2048. Jack and Rosco at home; evidence wall still reflects the unresolved search and existing evidence only. Objective candidate: Meet Walter. Arrival location and route remain unresolved; no forced new evidence, no invented family whereabouts. HUD hidden during cinematic, then restored when player control returns.
- Jack (quietly, to Rosco; optional): “I'll be back.”
- No additional dialogue needed. Let the house and evidence wall carry the passage of time.

### M19-S02 — Both Banks (opening conversation / investigation)
Meet Walter at a verified accessible location near the dam or on its established approach. Working water flow makes the partly functional condition visually clear. Investigate what the two sides cannot coordinate. Walter is a practical engineer and longstanding friend, not an exposition device. 
- Walter (approved verbatim, active CSV row 131; placement within opening still draft): “We kept the water moving. Never got the two banks talking again.”
- Jack: “So the dam still works?”
- Walter: “Parts of it. Keeping it running and getting people working together are two different problems.”
- Jack: “What do you need?”
- Walter: “A way for both sides to hear each other. Then we can start fixing the rest.”
Objective candidate: Inspect the communication points with Walter. Do not infer facilities from atlas pixels.

### M19-S03 — Get through (playable traversal / character exchange)
A supported route across or around the structure becomes discoverable through assessment. Candidate obstacles: damaged walkway, obstructed access and a ladder, using approved movement/contact rules. No route geometry or elevation specified. If supported by the faction/mission review, a finite Ascended presence forces a distinct encounter; no waves or compulsory Nexus/Dominion confrontation. Walter remains an independent engineer and helps without completing the puzzle for Jack. 
- Walter: “I used to come out here and complain about the paperwork.”
- Jack: “You still would.”
- Walter (small smile): “Probably.”
- On a blocked route, conditional: Jack: “We'll find another way.”
- Walter: “I'll look from here. Let me know what you find.”
Optional dialogue only once per meaningful trigger. Interrupt and resume naturally around action where appropriate. Checkpoint before a dangerous traversal or encounter; no checkpoint that strands a companion or bypasses the required repair.

### M19-S04 — Find the signal (playable engineering puzzle)
Proposed fictional paired communications terminals, one serving each bank, restored through inspecting clues, matching circuit/status information and validating a link. The actual communications technology and control boundaries are not yet approved. Use game-specific abstractions; do not simulate operational dam controls or force water changes. Normal has subtle hints and Walter can assist; Medium fewer repeat hints; Difficult subtle only. 
- Jack: “I've got a signal here. You getting anything?”
- Walter: “Not yet. Keep looking. Something's still missing.”
- On successful link, only after gameplay verification: Walter: “There it is. Hold on…”
- Unnamed local worker, temporary proposed voice only: “We can hear you.”
- Jack: “Can you hear both sides?”
- Walter: “Clear enough.”
Objective candidate: Restore and test communications from both banks. Verify sustained result, not just a scripted cutscene. Preserve the existing flow and approved seasonal/world persistence.

### M19-S05 — Something that lasts (resolution)
Show people coordinating work across the banks; the consequence is regional service recovery, with a plausible benefit to established communities and medical corridor, not a newly invented network or specific power grid outcome. The family search continues, and Walter acknowledges Jack as a friend. 
- Walter: “You know, a lot of people would have walked away.”
- Jack: “I can't.”
- Walter: “I know.”
- After a pause, Jack: “Let's make sure they can keep it running.”
- Walter: “We will.”
A quiet acoustic cue may emerge after success (new music not commissioned). No new family clue, reunion, Dominion reveal or next-mission handoff yet. Return destination and transition require review.

## Draft acceptance and dependencies
- Preserve approved chronology, M18 consequences and knowledge gates; summer seasonal view across both maps. Confirm exact opening line, source row 131, no duplicate speech or M17 regression.
- Confirm bank layout, route and access in one authoritative geography model; validate traversal, actual asset dimensions and shared atlas/player map. Legacy autumn entry remains a flagged source discrepancy until both current consumers verified.
- Define exact mission-critical interactions, optional conversations, difficulty and checkpoints; verify save/reload and no premature objective advance or mission softlock. Restore communications only after success; persistent service visible on return. Determine finite encounter roster and cause after geography/faction review.
- Engineering, requirements, tests, dialogue registry, storyboard, master, art, marketing/pitch and Command Center reconciliation grouped at scene approval gate. Existing DS-CAMPAIGN-005 and DS-REFUGE-08 are related; no new requirement admission or runtime verification claimed.
- Separate game development from sponsorship pipeline CPS-002; no render or new costs.

## Next review
Purpose approved and recorded. Confirm the overall scene/dialogue treatment and choose whether the playable challenge centers on a communications relay alone or includes local coordination controls (recommended relay plus local coordination, with water operations already partially functional). Resolve actual site access and detailed encounter design before mission closure. No mission 20 until M19 is comprehensively reviewed.
