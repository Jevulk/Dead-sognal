import json, pathlib
p=pathlib.Path(__file__).parent
# N,E,S,W; path on sloped cabinet face, not a square grid.
# Repeated glyphs necessitate reasoning from endpoint and etched junction anchors.
sides=[(3,1),(3,1),(3,1),(3,2),(0,2),(0,3),(1,3),(1,3),(1,3)]
symbols=['A','wave','ring','triangle','ring','cross','square','wave','star','B']
xy=[[14,23],[32,23],[50,23],[68,23],[68,46],[68,69],[50,69],[32,69],[14,69]]
# shuffled identifiers deliberately unrelated to ordering
ids=['H','C','F','A','I','D','G','B','E']
locations={
'H':('B',[-42,-15],'Bench parts tin','Boy points to the tin; Jack retrieves it.'),
'C':('B',[-35,-11],'Shallow drawer of labelled spares','Faded spare-parts label.'),
'F':('H',[-29,-20],'Canvas tool pouch on shelf','Discarded communications service tag.'),
'A':('P',[-10,-14],'Idle supply trolley tray','Loose token-shaped recess in tray; after battle only.'),
'I':('DE',[209,-9],'Inspection desk document tray','Old relay inspection sheet.'),
'D':('DE',[211,-16],'Small wall parts cabinet','Worn communications inventory label.'),
'G':('D',[215,-15],'Worktable beneath folded rag','Metal edge catches light.'),
'B':('D',[221,-15],'Spare-parts drawer below counter','Empty circular impression inside drawer.'),
'E':('DV',[227,-15],'Worker B’s parts case','Worker B identifies the case; Jack retrieves token.')}
tokens=[]
for i,key in enumerate(ids):
 r=(i*3+1)%4
 a,b=sides[i]
 tokens.append(dict(id=key,entry=(a-r)%4,exit=(b-r)%4,inGlyph=symbols[i],outGlyph=symbols[i+1],notch=(0-r)%4,location=dict(zip(['room','xy','prop','clue'],locations[key]))))
slots=[dict(id=i+1,xy=xy[i],entry=a,exit=b,notch=0,**({'boundaryOut':symbols[i+1]} if i in [2,5] else {})) for i,(a,b) in enumerate(sides)]
data=dict(status='authored candidate local placement design; no atlas geometry changes',terminal=dict(room='D',xy=[222.75,-8.9],face='west toward room interior',wall_mount=dict(wall='D east wall',wall_x=224,wall_inner_x=223.92,center=[223.77,-8.9],panel_center_z=1.65,interaction_stand=[222.75,-8.9],plaque_xy=[213.7,-11.2],status='owner-approved wall mount and eye-level design; metric dimensions provisional'),bankB='I3 entry plaque',lamps=dict(green=[86,18],red=[93,18]),power=[88,83],units='panel percent'),slots=slots,tokens=sorted(tokens,key=lambda x:x['id']),endpoints=['A','B'],legend={'A':'○ ═','B':'△ ≡','wave':'≈','ring':'○','triangle':'△','cross':'✚','square':'□','star':'✦'})
(p/'terminal.json').write_text(json.dumps(data,indent=2)+'\n')
