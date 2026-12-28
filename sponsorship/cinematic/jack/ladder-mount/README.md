# V13 purposeful ladder mount

Owner 2026-12-28: Jack approaches the ladder purposefully and intentionally, makes a natural lunge and controlled hop onto it while making predetermined contacts; hands reach the ladder first, then feet land on the rungs. Retain prior centered alignment and realistic contact direction.

V13 technical proxy reuses 65 existing actions without modifying signatures and adds one provisional mount action (66 total). 481 saved-file samples; hand markers established at 1.04s and 1.20s, takeoff scheduled at 1.32s, boot markers at 1.56s and 1.80s. No pose jump at join to V12 ascent, two hand support markers during hop, near-zero ladder and ground marker drift at fixed contacts; maximum pose interpolation error 3.846 mm. Timings are provisional, not owner-approved exact timings. Marker geometry only; visual realism, hand/finger grip, boot and ladder collision, forces, equipment, dismount and runtime acceptance remain open.

Copy motion_library.py and ladder_contact.py from ../ and ../ladder-contact/ respectively into this folder. With the saved V12 rig, run Blender in background with build.py, then reopen generated V13 blend with verify.py. render.py uses saved-preview.json and Pillow/FFmpeg. The source .blend and private diagnostic are retained in the project's Library; no final character or gameplay footage.
