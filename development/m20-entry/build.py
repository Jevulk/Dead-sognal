from pathlib import Path
import json
p=Path(__file__).parent
d=p.parent
nodes=[n for n in json.loads((d/'objectives/campaign.json').read_text())['nodes'] if n['mission']==19 or n['id']=='M20-O01']
assert len(nodes)==7
nodes[0]['activationAfter']=None
geo=json.loads((d/'ashford_geography.json').read_text())
selected={'canvas':geo['canvas'],'atlas':{'canvas':geo['atlas']['canvas'],'pins':{k:geo['atlas']['pins'][k] for k in ('Dam','Spill','Rail','Home','Lab','Helix','Zero')},'roadWaypoints':{k:geo['atlas']['roadWaypoints'][k] for k in ('Spill Dam','Rail Spill','Home Rail')}},'localCoordinates':{'Lab':geo['localCoordinates']['Lab']},'coordinates':{k:geo['coordinates'][k] for k in ('Hawthorne Dam','Spillway','Refuge','Mercer residence','Helix','Helix Campus')},'facilityResolution':geo['facilityResolution'],'facilityArrivalR50':geo['facilityArrivalR50']}
terminal=json.loads((d/'m19-terminal/terminal.json').read_text())
payload={'data':{'nodes':nodes},'terminalData':terminal,'geography':selected}
template=(p/'entry.template.html').read_text()
assert template.count('/* ENTRY_DATA */')==1
(p/'index.html').write_text(template.replace('/* ENTRY_DATA */',json.dumps(payload,ensure_ascii=False,separators=(',',':'))))
