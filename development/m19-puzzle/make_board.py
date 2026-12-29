import json,random
from pathlib import Path
R=Path(__file__).parent
# Purely fictional symbol alignment, unrelated to operational infrastructure.
frame={(0,1,0):'star',(1,0,3):'bankA',(1,2,1):'bankB',(2,1,2):'moon'}
def border(r,c,d):
 return frame.get((r,c,d),'blank') if (d==0 and r==0 or d==1 and c==2 or d==2 and r==2 or d==3 and c==0) else None
def rotate(e,n):return tuple(e[(i-n)%4] for i in range(4))
def gen(seed):
 rng=random.Random(seed); e=[[None]*4 for i in range(9)]
 for r in range(3):
  for c in range(3):
   i=r*3+c
   for d in range(4):
    b=border(r,c,d)
    if b is not None:e[i][d]=b
   if c<2:e[i][1]=e[i+1][3]=rng.choice(['circle','triangle','square','wave'])
   if r<2:e[i][2]=e[i+3][0]=rng.choice(['circle','triangle','square','wave'])
 # randomize tile order and orientation, IDs deliberately not positional
 raw=[(i,rotate(p,rng.randrange(4))) for i,p in enumerate(e)];rng.shuffle(raw)
 return [{'id':chr(75+i),'edges':list(p)} for i,(_,p) in enumerate(raw)]
def solve(tiles,limit=2):
 solutions=[]; nodes=0
 def dfs(arr,used):
  nonlocal nodes
  nodes+=1
  if len(solutions)>=limit:return
  i=len(arr)
  if i==9:solutions.append(arr[:]);return
  r,c=divmod(i,3)
  for t in tiles:
   if t['id'] in used:continue
   seen=set()
   for q in range(4):
    p=rotate(t['edges'],q)
    if p in seen:continue
    seen.add(p)
    if any(border(r,c,d) is not None and p[d]!=border(r,c,d) for d in range(4)):continue
    if r and p[0]!=arr[i-3][2][2]:continue
    if c and p[3]!=arr[i-1][2][1]:continue
    dfs(arr+[(t['id'],q,p)],used|{t['id']})
 dfs([],set());return solutions,nodes
for seed in range(1,200):
 tiles=gen(seed);sol,nodes=solve(tiles)
 if len(sol)==1 and nodes>=18 and len({tuple(sorted(t['edges'])) for t in tiles})>=8:
  break
else:raise Exception('no unique board')
board={'status':'candidate fictional puzzle; no real equipment operations','seed':seed,'size':3,'edge_order':['N','E','S','W'],'tiles':tiles,'frame':[{'row':r,'col':c,'side':d,'symbol':v} for (r,c,d),v in frame.items()],'blank_boundary':True,'ids':{'A':'circle above two bars','B':'triangle above three bars'},'rules':'Place all nine unique modules, rotate in 90-degree increments; adjacent glyphs must match and exterior edges must match the visible frame. All remaining frame edges blank. No tile auto-placement or solution reveal.','solver_evidence':{'unique_solutions':len(sol),'search_nodes':nodes}}
(R/'board.json').write_text(json.dumps(board,indent=2)+'\n')
print(seed,nodes,len(sol),[(t[0],t[1]) for t in sol[0]])
