# Jack resting and emotional body language — Foundation 03
2026-12-27 · CPS-001 · zero additional expense · private cinematic technical foundation

## Decision and scope lock
Owner approved Foundation 02 (38 body/facial Actions) and requested: sitting on any appropriate surface, both feet flat on ground, forward torso, elbows supported on knees; hands relaxed on thighs or covering face to express emotion/exhaustion. For casual object leaning, use straighter crossed legs and one shoulder resting on surface. These are locked design directions, not final character/engine acceptance. Existing fence, vehicle, ladder, weapons, locomotion and facial design unchanged; the new shoulder-rest variant is preferred for relaxed scenes and the original back-lean stays available for other staging. Existing v2 archive retained. Trace DS-ANIMATION-06, DS-EMOTION-EXPRESSION, DS-EMOTION-03A, DS-CHARACTER-05 and CPS-001. No story, geographic, HUD, marketing or gameplay release changed.

## Implemented
14 new body Actions: Sit_Down, Sit_Thighs_Rest, Sit_Face_Cover_Enter/Hold/Release, Sit_Stand, Sit_Thighs_Low/High; Shoulder_Rest_Enter/Idle/Exit and mirrored Shoulder_Right_Enter/Idle/Exit. Total 42 body plus 10 facial (52 total). Seated variations tested at provisional 0.40/0.46/0.52 m seat surfaces with planted feet and supported elbows during hold. Adapt to suitable objects subject to actual surface/clearance detection; not literally any height, slope or obstacle. Face-cover includes existing grief facial coefficients scaled by cover, downturned head, breath channel and blinking. Breath is a control parameter not skin/chest simulation. Shoulder rest independently supports one shoulder and comparatively straight crossed legs; no real contact loads simulated. Optional fixture collections are hidden by default.

## Independent evidence and correction
- 201 samples per new clip; analytic target and contact checks, saved Blender bone-length, marker and head-to-neck checks. Test: rest-test-result.json. Face-cover uses an illustrative cheek-to-hand segment approximation, not deformable flesh/palm contact.
- Visual review found detached head anchors in 13 legacy Actions (stale transform evaluation). Repaired head transforms only in v3; original V2 archive and canon remain unchanged. Full Action hashes for 38 prior Actions verified before repairs; all other curve signatures and unaffected Actions unchanged after repair. Post-save full-frame check over all 52 Actions passed; maximum saved head-neck marker gap 0.0000004 m. See legacy-head-repair.json and final-verification.json.
- Preview is a 21.58s 640x360 silent projection of evaluated new rig joints over illustrative surfaces. No photorealistic Jack, physical collision, actual performance or game engine acceptance. 
- Exact approved individual Jack likeness remains unresolved: asset-register identifies Family-Breakfast.png as candidate only; title search did not establish a verifiable approved individual reference or existing production mesh. Do not substitute a new face. Next priority recover exact approved individual reference, create/retarget suitable skinned mesh, then validate hand/face/boot/seat/wall surface contact, weight shift, transitions, facial microexpressions, breathing and performance. Continue optional casual movement backlog (doors, carrying, hat, water, Rosco) without altering story decisions.
- E04/E16/E17 stay open. No 4K render, external publication, game/atlas change or expense.

## Reproduction
Using archived Foundation 02 .blend, Blender 4.3.2:
1. `blender -b /path/DEAD-SIGNAL-Jack-Interactions-v2.blend -t 2 --python build_rest.py -- /output`
2. `blender -b /output/DEAD-SIGNAL-Jack-Rest-Foundation-v3.blend -t 2 --python test_rest.py -- /output`
3. `blender -b /output/DEAD-SIGNAL-Jack-Rest-Foundation-v3.blend -t 2 --python repair_legacy_head.py -- /output`
4. `blender -b /output/DEAD-SIGNAL-Jack-Rest-Foundation-v3.blend -t 2 --python verify_repaired.py -- /output`
5. `python make_rest_preview.py /output /preview.mp4` (Pillow, FFmpeg)
Archive contains V1 and V2 code dependencies; Git sources use original sibling/parent modules. Original private .blend not committed to GitHub.
