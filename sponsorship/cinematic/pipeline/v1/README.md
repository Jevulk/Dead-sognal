# DEAD SIGNAL — Cinematic pipeline V1 (technical prototype)

The owner approved parallel storyline development and cinematic infrastructure, keeping sponsorship and game workstreams separate and incurring no new expense. This prototype is not a new mission, canon scene, final animation, photoreal asset, or release.

## Reproduce
Requires Blender 4.3.2 (or compatible), Python 3 and FFmpeg/ffprobe. Obtain the existing V27 package in the user's authorized Library (asset-registry.json records its Library ID and exact .blend SHA-256); extract the .blend. Run from this directory:

```sh
python test_pipeline.py
python run.py --source /path/to/DEAD-SIGNAL-Jack-Anatomical-Left-Hand-v27.blend --output preview.mp4 --audit preview-audit.json
python run.py --source /path/to/DEAD-SIGNAL-Jack-Anatomical-Left-Hand-v27.blend --recipe reordered-recipe.json --output reordered.mp4 --audit reordered-audit.json
```

The source is read-only; shot cache is keyed by the source digest, clip bindings, render settings, renderer digest and Blender version. It verifies both cached content digest and video format; only missing/changed shots are rendered. The final video is concatenated without re-encoding. Keep the cache between runs. A shot recipe may reorder or repeat registered clips with unique shot IDs. The registry contains two tested clips, not all actions; rejected pickup actions and production mode are blocked. Hard cuts only. The source file has 89 actions (87 original, 2 V27 hand/fixture). Audits are technical evidence only.

Cold test: 86 rendered frames; warm test: 0 rendered frames, two cache hits, identical output hash; reordered shots: 0 renders, two hits and different output hash. All 7 recipe policy tests passed. No image generation invoked. Timings are host measurements, not account usage savings. Future: approved asset registry and per-clip geometry tests, validated arm/hand retargeting, camera and audio templates, continuity checks, curated photoreal assets and 4K only after gates. Select an already approved Golden Age scene only after reviewing its exact recorded requirements.

## Usage guard (2026-12-29)
Before any preview render, inspect the exact cache and planned number of **new** frames. Default ceiling: 120 new preview frames per invocation (engineering safety default, not an account allowance). Use zero for cache-only assembly. An explicit larger preview budget can be set only when needed; production remains blocked.

```sh
python run.py --source /path/to/library.blend --cache /path/to/cache --plan-only --max-new-frames 0
python run.py --source /path/to/library.blend --cache /path/to/cache --output preview.mp4 --audit preview-audit.json --max-new-frames 0
```

Preflight never renders or writes a shot cache; exit 2 when over budget. Normal runs reject excessive new frames before starting, and check the limit again if a cache entry changes. Repeated equivalent shots count once toward new renders. Existing verified cache keys remain compatible. See preflight-warm.json, preflight-cold.json and preflight-replay-audit.json: 11 tests passed, cold plan predicted 86 new frames and was refused at zero; warm replay rendered zero, with identical original output hash. No new image or video frames, no paid service. Actual ChatGPT allowance is not measured.

Next integrated scene candidate (not a new story approval): M01 scene 3 front-door/porch interaction, using development/CANON_DECISION_M01.md. Existing V27 isolated grip is provisional, not validated on Jack's approved body or Mercer residence door; no render until geometry/contact, canonical home source, civilian wardrobe, environmental interaction, neighbor timing, dialogue/audio and camera requirements are verified. Scene 4 vehicle entry is not eligible while corrected entry remains blocked. Do not fabricate missing assets or use the proxy montage as story footage.
