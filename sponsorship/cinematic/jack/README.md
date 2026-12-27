# Jack movement and emotional performance — Foundation 01
2026-12-27 · CPS-001 · private technical concept, not finished gameplay/trailer

User directed a reusable library for Jack's walking, running, climbing, rifle/pistol raising and emotional states. Consistent with DS-ANIMATION-06, DS-EMOTION-EXPRESSION, DS-EMOTION-03A and DS-CHARACTER-05. The exact approved Jack artwork, cap, silhouette, story, atlas and gameplay requirements are unchanged. Approximate dimensions and timing here are provisional diagnostic choices, not canon.

## Implemented and tested
- Blender 4.3.2 geometric rig, 16 segment bones plus root, 16 body Actions: idle, walk, run, sprint, crouch enter/idle/exit, cover lean, partial turn in place, step up, mantle onto a generic platform, jump/land, rifle raise/lower, pistol raise/lower.
- 10 face Actions: neutral, fear, grief, joy, affection, anger, relief, guilt, resolve, concealed mixed. Twelve channels include brows, eye squint/blink/gaze, smile/frown, jaw, lip press, cheek and breath parameter. Breath has no body deformation yet.
- Independent saved-file and dense mathematical test: 26 Actions loaded, 101 samples per body motion, fixed limb lengths, analytic planted-foot sample drift <= 0.000001 m, worst target residual ~0.02138 m (mantle); facial driver responds. No actual physical collision or photoreal performance validation. 
- A private editable .blend, low-resolution 11s silent joint animation and facial review were retained privately. No actual approved artwork or rendered media in GitHub. Source scripts are reusable; see test-result.json and rig-audit.json.
- No extra expenses, no 4K render, no public release, no game implementation, no requirement closure. Sponsorship E04/E17 remain open; E16 final cinematic remains open. 

## Reproduction
Run `blender -b -t 4 --python build_jack_rig.py -- /absolute/output-directory` (see script argument usage), then `JACK_TEST_OUT=/absolute/output-directory blender -b /absolute/output-directory/DEAD-SIGNAL-Jack-Movement-Foundation.blend -t 2 --python test_motion_library.py`. Preview generation: `python make_preview.py /absolute/output-directory /absolute/preview.mp4` with Pillow and FFmpeg. Diagnostic preview projects evaluated saved joint motion; inert prop lines are illustrative, not exact rendered props.

## Required before production approval
Preserve approved likeness and clothing; rig and skin complete approved model; improve pelvis/foot impact, climb-over/drop variants, hand and finger contact, collision/cap/prop constraints, acceleration/deceleration and transitions, seated and environment interactions; add muscle-based face, asymmetry, lip sync, breath and micro-expression; verify animation blending, root motion, gameplay camera, performance and user visual acceptance. Run explicit asset/rights and story-context reconciliation before any publication. Do not mark approved scene or production milestone complete until verified.
