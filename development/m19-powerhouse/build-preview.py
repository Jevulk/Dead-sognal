"""Generate a candidate runtime preview from R14 without editing source or atlas."""
from pathlib import Path
import json,re
p=Path(__file__).resolve().parent
c=json.loads((p/'candidate.json').read_text())
s=(p.parent/'m19-vertical-slice/index.html').read_text()
a=s.index('const geometry=')+len('const geometry=')
b=s.index(';\n// Candidate local actor blocking',a)
g=json.loads(s[a:b]);assert g==json.loads((p.parent/'m19-physical/geometry.json').read_text())
g['collision_rects'] += [{'id':x['id'],'rect':x['rect']} for x in c['footprints']]
s=s[:a]+json.dumps(g,ensure_ascii=False)+s[b:]
s=s.replace('R14 integrated metric dam graybox','R16 candidate powerhouse collision graybox')
(p/'index.html').write_text(s)
