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
