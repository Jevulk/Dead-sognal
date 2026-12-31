from pathlib import Path
p=Path(__file__).parent
template=(p/'encounter.template.html').read_text()
for token,name in [('/* HISTORY_SOURCE */','history.cjs'),('/* ENCOUNTER_SOURCE */','encounter.js')]:
 assert template.count(token)==1
 template=template.replace(token,(p/name).read_text())
for token,name in [('/* GUIDANCE_SOURCE */','guidance.js'),('/* M7_GUIDANCE_SOURCE */','m7-guidance.js'),('/* PERSISTENCE_SOURCE */','persistence.js'),('/* M7_LINKED_SAVE_SOURCE */','m7-linked-save.js')]:
 assert template.count(token)==1
 template=template.replace(token,(p.parent/'objectives'/name).read_text())
token='/* CAMPAIGN_DATA */'
assert template.count(token)==1
# Only ship this rehearsal's steps and the immediate M8 handoff, not unreconciled future story.
import json
all_data=json.loads((p.parent/'objectives/campaign.json').read_text())
nodes=[n for n in all_data['nodes'] if (n['mission']==7 and n['runtime']=='isolated_rehearsal') or (n['mission']==8 and n['runtime']=='handoff_preview_only')]
# The first rehearsal objective begins mid-campaign; omit unimplemented predecessor.
nodes[0]['activationAfter']=None
nodes[-1]['next']=None # Stop at the immediate, unloaded handoff.
template=template.replace(token,json.dumps({'nodes':nodes},ensure_ascii=False,separators=(',',':')))
(p/'index.html').write_text(template)
