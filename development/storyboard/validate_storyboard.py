"""Validate the R50 derivative, not a substitute for master canon validation."""
import json,re,sys,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
d=json.loads((root/'campaign_storyboard.json').read_text())
base=json.loads((root/'../mission_continuity.json').read_text())
cards=d['cards']
assert len(cards)==25
assert [c['mission'] for c in cards]==list(range(1,22))+[None]*4
for m,c in zip(base['missions'],cards):
 assert (m['title'],str(m['year']))==(c['title'],c['year']),(m['id'],m['title'],c['title'])
assert len(set(c['art'] for c in cards))==25
required=['title','phase','year','season','weather','location','cast','art','artType','artCaption','description','objectives','conflict','evidence','importance','transition','review','sources','hook','nextHook']
for c in cards:
 for k in required: assert c.get(k),(c['id'],k)
 assert (root/'art'/c['art']).is_file()
s=(root/'index.html').read_text()
assert re.findall(r'<article id="([^"]+)" class="sheet mission"',s)==[c['id'] for c in cards]
for url in re.findall(r'<img[^>]+src="([^"]+)"',s): assert (root/url).is_file(),url
assert 'E05' in s and 'E06' in s and 'E07' in s and 'Helix is the only lab; Site Zero is separate.' in s
assert 'M08' in [x['id'] for x in d['marketPositioning']['publicTeaserCards']]
assert 'F02' not in [x['id'] for x in d['marketPositioning']['publicTeaserCards']]
if len(sys.argv)>1:
 import fitz
 pdf=fitz.open(sys.argv[1]); assert len(pdf)==30
 for i,c in enumerate(cards):
  pg=pdf[i+3]; txt=' '.join(pg.get_text().split())
  assert c['title'] in txt,(c['id'],txt[:100])
  for heading in ['MISSION OBJECTIVES / PLAYABLE BEATS','BATTLE / CONFLICT','EVIDENCE AND KNOWLEDGE GAINED','WEATHER / CONDITIONS','WHY IT MATTERS']: assert heading.lower() in txt.lower(),(c['id'],heading)
  assert len(pg.get_images())>=1
  for b in pg.get_text('blocks'):
   assert b[0]>=0 and b[1]>=0 and b[2]<=pg.rect.width+0.1 and b[3]<=pg.rect.height+0.1,(c['id'],b)
print('PASS: 25 cards, 21 numbered missions, baseline chronology, required fields, evidence guardrails, valid art links and PDF bounds (if supplied).')
