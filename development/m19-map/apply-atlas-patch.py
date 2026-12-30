"""Patch the ORIGINAL private Atlas-137 view, retaining artwork, pins, routes and timeline.
Usage: python apply-atlas-patch.py /path/to/dist/Atlas-137.html
Copy objective-map.js beside it. Use validated current atlas-spatial.json and atlas-continuity.json.
This authoring preview is not a live player-state bridge.
"""
from pathlib import Path
import sys,hashlib
p=Path(sys.argv[1]);s=p.read_text()
if 'id="m19ObjectivePhase"' in s: raise SystemExit('Already patched: do not apply twice')
if hashlib.sha256(p.read_bytes()).hexdigest()!='74c1ef645db990693c0cc19485058d2c031384b2dfbf2eb307811b0f877c8b75': raise SystemExit('Original atlas revision changed; reconcile before applying')
def replace(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
replace('</svg></div><div id="pins">','</svg><div id="m19ObjectiveRing" hidden style="position:absolute;pointer-events:none;box-sizing:border-box;border:2px solid #ffd68b;background:#f5bc5530;border-radius:50%;transform:translate(-50%,-50%);z-index:2"></div></div><div id="pins">')
replace('<div id="syncGaps"></div>','<div id="syncGaps"></div><div id="m19ObjectivePanel" hidden><label for="m19ObjectivePhase">Mission 19 repair objective preview</label><select id="m19ObjectivePhase"><option value="before">Before repair objective</option><option value="repair">Repair communications active</option><option value="acknowledged">Both banks acknowledged</option></select><p id="m19ObjectiveNote" aria-live="polite"></p></div>')
replace('<script>\n','<script src="objective-map.js"></script><script>\n')
replace("Object.assign($('plane').style,{width:w+'px',height:h+'px',transform:'translate('+X+'px,'+Y+'px)'})","Object.assign($('plane').style,{width:w+'px',height:h+'px',transform:'translate('+X+'px,'+Y+'px)'})\nrenderM19Objective();")
replace("async function loadShared(){",'''function renderM19Objective(){
 const panel=$('m19ObjectivePanel'),ring=$('m19ObjectiveRing'),note=$('m19ObjectiveNote');
 const selected=sharedAtlas?.atlas?.legacySceneToMission?.[String(m)]===19;
 panel.hidden=!selected;ring.hidden=true;if(!selected)return;
 try{const model=M19ObjectiveMap.fromGeography(sharedAtlas),phase=$('m19ObjectivePhase').value,p=M19ObjectiveMap.stateFor(model,M19ObjectiveMap.reviewState(phase),'atlas');
 Object.assign(ring.style,{left:p.left+'%',top:p.top+'%',width:p.width+'%',height:p.height+'%'});ring.hidden=p.regional!=='search';note.textContent=ring.hidden?'Objective ring hidden · private design preview.':'General dam search ring · no exact terminal marker · private design preview, not live game state.';}
 catch(e){note.textContent='Objective preview unavailable: shared geography does not match.';}
}
$('m19ObjectivePhase').onchange=renderM19Objective;
async function loadShared(){''')
p.write_text(s)
