# M19 R17 — character movement and camera study

Owner authorized the next character-integration milestone; this is a technical candidate, not approval of new Jack artwork. The existing V27 rigid-volume body and BODY_Walk are reused without modifying the original 89-action library. No weapons added. The R16 powerhouse derivative retains 446 preexisting object transforms/types at the initial frame. Canonical geography, R6 story, protected actors, nine repair tokens, puzzle solution and eye-level terminal unchanged.

## Reproduce
Use Blender with the generated R16 powerhouse-study.blend (see ../m19-powerhouse/README.md) and the existing V27 archive (DEAD-SIGNAL-Jack-Anatomical-Left-Hand-v27.zip, Library libfile_cc6d80509d1c8191a6bdb6f2fce9f58e). Extract the V27 blend to sibling jack-hand-v27/DEAD-SIGNAL-Jack-Anatomical-Left-Hand-v27.blend; integrate.py checks its SHA-256. The generated blends and intermediate frames are not committed.
- python camera-test.py
- blender -b ../m19-powerhouse/powerhouse-study.blend -t 4 --python integrate.py
- blender -b character-powerhouse-study.blend -t 4 --python verify.py
- Optional: rerender the technical preview with reframe.py (26 mm lens). Frames 1–101, step 2, 25 fps timeline; preview encodes the 51 JPEGs at 0.08 seconds each into H.264.

## Checks
105 static camera/movement cases; 101 baked and reopened actor/camera samples; four cycles, 4.12 m measured axial displacement, 120 planted-foot intervals, maximum skeletal foot drift 0.00191 mm. Source walk signature preserved. Reopened camera max position error 0.00077 mm. 221 independent R16 integrated assertions pass unchanged. The camera is geometry-based and retracts in obstruction tests; actual straight walk has an unobstructed 3.03 m boom. Camera lens widened after first preview to show the feet. Preview is a silent 640×400 technical workbench render, 4.12 seconds, not 4K or final art.
Proxy walking eye height 1.570–1.616 m; do not infer final standing height or change approved 1.65 m candidate terminal center based on this. Lowest proxy mesh 10 mm above floor. Skeletal foot tests are not ground-contact validation for a final skin.

## Remaining
Approved photoreal facial likeness, clothing and cap remain the source-of-truth references; current mannequin is NOT approved likeness. Final skinned body, standing eye-height calibration, full-body terminal contact, dynamic collision/combat cover, runtime camera and physical iPhone acceptance remain open. No live game release or site publication claimed; no additional spending.

R18 derivative: [full-body contact study](../m19-fullbody/README.md). R17 gait source and approved appearance references unchanged.
