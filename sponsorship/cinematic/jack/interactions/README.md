# Jack Interaction Foundation 02 — approved scope and technical evidence
2026-12-27 · CPS-001 · sponsorship cinematic workstream · zero additional expense

## Approval and trace
The owner expressly accepted Foundation 01 and directed continued development, including entering cars/trucks, casual fence lean with one foot resting on the bottom rail, wall lean, and ladder climbing. Foundation 01 is locked as the approved **technical development baseline**, not a final likeness, gameplay animation or production-quality visual acceptance. All 26 prior saved Action keyframe signatures are identical in the v2 .blend. Preserve Jack's exact approved reference, low baseball cap, scale and appearance; no story, geography, vehicle design, game design behavior or requirements were overridden. Trace: DS-ANIMATION-06, DS-EMOTION-EXPRESSION, DS-EMOTION-03A, DS-CHARACTER-05. E04/E16/E17 remain open.

## Added
12 body Actions: Fence_Lean_Enter/Idle/Exit, Wall_Lean_Enter/Idle/Exit, Car_Enter/Exit, Truck_Enter/Exit, Ladder_Ascend/Descend.
- Fence: asymmetric foot-on-low-rail stance, wrist contact at top rail, grounded support foot, subtle shifting idle.
- Wall: approach, weight shift, hold and departure; alternate support points.
- Vehicle: separate provisional floor/seat heights; staggered foot support and pivot into seated pose; reversed clip is a prototype exit. No door actuation, vehicle control or collision validated.
- Ladder: one 0.30m up/down cycle with alternating hand/foot endpoints and at least three fixed contact markers throughout. Not whole ladder mounting/dismounting.
- Five optional geometric fixture collections (fence, wall, car, truck, ladder), hidden by default. Enable corresponding collection to inspect; illustrative dimensions only. Low-resolution video projects actual evaluated joint samples over illustrative stage references, not rendered photorealism.
- 201 normalized pose samples per new Action; reopen .blend and compare original action keyframe signatures, fixed segment lengths, reachable targets, contact drift, ladder displacement, fence asymmetric height. Exact results in interaction-test-result.json. Contact mechanics/weight, real mesh, collider, palm/finger and boot surface intersection, transitions, true root motion and gameplay not verified.

## Reproduce
Use original Foundation 01 .blend (private source bundle). Blender 4.3.2:
`blender -b /path/DEAD-SIGNAL-Jack-Movement-Foundation.blend -t 2 --python build_interactions.py -- /absolute/output`
`blender -b /absolute/output/DEAD-SIGNAL-Jack-Interactions-v2.blend -t 2 --python test_interactions.py -- /absolute/output`
`python make_interaction_preview.py /absolute/output /absolute/preview.mp4` (Pillow, FFmpeg).
Private zip includes prior motion_library.py as dependency; Git uses parent jack/motion_library.py. Original source and private v1 package retained.

## Next
Prioritize approved Jack likeness and skinned character mesh/rig retargeting; preserve master asset design. Improve transitions, foot/hand contact, full ladder mount/dismount, door open/close, cabin clearances, genuine wall/fence support, weapon vs environment transitions and muscle/facial deformation; verify physically and in actual game engine. No final 4K until staged gates, no outreach, no public release.
