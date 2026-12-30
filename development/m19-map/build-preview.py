from pathlib import Path
import hashlib,json
here=Path(__file__).resolve().parent; root=here.parent; src=root/'m19-encounter/index.html'; s=src.read_text()
assert hashlib.sha256(src.read_bytes()).hexdigest()=='988b9f5e9935a443f98856f3dbd8e637ae2d96f36ea2f5475fe329a8a3830f63'
g=json.loads((root/'ashford_geography.json').read_text())
# Build projection from source, never hand-copy an independent geographic model.
subset={k:g[k] for k in ('canvas','coordinates','objectiveOverlays')}
subset['atlas']={k:g['atlas'][k] for k in ('canvas','pins')}
def replace(a,b):
 global s
 assert s.count(a)==1,a[:80]
 s=s.replace(a,b)
import re
m=re.search(r'const overlay=.*?;\n',s)
assert m
replace(m.group(),(here/'objective-map.js').read_text()+'\nconst mapModel=M19ObjectiveMap.fromGeography('+json.dumps(subset,ensure_ascii=False)+');\n')
replace('<img src="../atlas-art/aged.webp"', '<img id="objectiveArtwork" src="../atlas-art/aged.webp"')
replace("function ringState(){return s.repair&&!s.failed&&!s.completed?'search':'hidden'}","function mapPresentation(){return M19ObjectiveMap.stateFor(mapModel,s,s.mapView==='Atlas'?'atlas':'player')}\nfunction ringState(){return mapPresentation().regional}")
replace("case'puzzle':case'ack':return s.farTag?spots.relay:null;","case'puzzle':case'ack':return mapPresentation().local==='terminal'?spots.relay:null;")
m=re.search(r'function renderMap\(\)\{.*?\}\n',s);assert m
replace(m.group(),"""function renderMap(){const p=mapPresentation(),r=$('ring'),art=$('objectiveArtwork');r.style.display=p.regional==='search'?'block':'none';r.style.left=p.left+'%';r.style.top=p.top+'%';r.style.width=p.width+'%';r.style.height=p.height+'%';r.style.aspectRatio='auto';art.style.clipPath=p.clip;art.style.opacity=p.artworkVisible?'1':'0';$('atlasView').setAttribute('aria-pressed',String(s.mapView==='Atlas'));$('playerView').setAttribute('aria-pressed',String(s.mapView!=='Atlas'));$('mapCaption').textContent=s.mapView+' · '+(p.regional==='search'?'Repair Dam Communications — general dam area; exact relay undisclosed on regional map.':!p.artworkVisible?'Dam vicinity undiscovered.':'No active communications search ring.')}\n""")
replace('ringState,encounterTick','ringState,mapPresentation,encounterTick')
replace("mapView:\"Atlas\"","mapView:\"Jack’s map\"")
(here/'index.html').write_text(s)
