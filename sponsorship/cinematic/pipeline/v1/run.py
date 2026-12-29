"""Manifest-driven non-destructive cinematic preview assembler, no external services."""
import argparse,hashlib,json,math,os,shutil,subprocess,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def command(args,**kw):return subprocess.run(args,check=True,**kw)
def probe(p):
 v=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,nb_frames,r_frame_rate','-of','json',str(p)]))['streams'][0]
 return (v['width'],v['height'],int(v['nb_frames']),v['r_frame_rate'])
def validate(reg,r):
 if r.get('schema_version')!=1 or reg.get('schema_version')!=1 or r.get('mode')!='preview':raise ValueError('Only schema 1 preview recipes permitted')
 if r.get('transition')!='cut' or r.get('audio')!='none':raise ValueError('Only hard cuts and silent preview supported')
 if not all(type(r.get(k)) is int for k in ('width','height','fps')) or not(160<=r['width']<=1280 and 90<=r['height']<=720 and r['width']%2==r['height']%2==0 and 4<=r['fps']<=24):raise ValueError('Invalid preview format')
 if not isinstance(r.get('shots'),list) or not 1<=len(r['shots'])<=30:raise ValueError('Invalid shot count')
 ids=set()
 for s in r['shots']:
  if set(s)!={'id','clip'} or not isinstance(s['id'],str) or not s['id'] or s['id'] in ids:raise ValueError('Invalid/duplicate shot')
  ids.add(s['id']);c=reg['clips'].get(s['clip'])
  if c is None or set(c['bindings'].values())&set(reg['blocked_actions']):raise ValueError('Unknown or blocked clip')
  if not c['end']>c['start'] or c['source_fps']<=0:raise ValueError('Invalid source range')
 return True
def shot_spec(reg,r,shot,source_digest,renderer,version):
 c=reg['clips'][shot['clip']]
 n=math.ceil((c['end']-c['start'])/c['source_fps']*r['fps'])
 spec={'clip':c,'width':r['width'],'height':r['height'],'fps':r['fps'],'frame_count':n}
 key=digest({'source':source_digest,'renderer':renderer,'blender':version,'spec':spec})
 return spec,key,(r['width'],r['height'],n,f"{r['fps']}/1")
def cache_valid(cache,key,expect):
 cached=cache/(key+'.mp4');meta=cache/(key+'.json')
 try:return cached.is_file() and meta.is_file() and sha(cached)==json.loads(meta.read_text())['sha256'] and probe(cached)==expect
 except Exception:return False
def plan(reg,r,cache,source_digest,renderer,version,budget):
 validate(reg,r)
 if type(budget) is not int or budget<0:raise ValueError('Frame budget must be a nonnegative integer')
 seen=set();records=[];frames=0;total=0
 for shot in r['shots']:
  spec,key,expect=shot_spec(reg,r,shot,source_digest,renderer,version)
  total+=spec['frame_count']
  state='repeat' if key in seen else 'cache_hit' if cache_valid(cache,key,expect) else 'render_required'
  if state=='render_required':frames+=spec['frame_count']
  seen.add(key)
  records.append({'id':shot['id'],'clip':shot['clip'],'cache_key':key,'state':state,'frames':spec['frame_count']})
 return {'recipe':r['id'],'mode':'preview_only','production_eligible':False,'frame_budget':budget,'new_frames_required':frames,'output_frames':total,'within_budget':frames<=budget,'shots':records,'image_generations':0}
def main():
 p=argparse.ArgumentParser();p.add_argument('--source',required=True,type=Path);p.add_argument('--recipe',type=Path,default=ROOT/'scene-recipe.json');p.add_argument('--registry',type=Path,default=ROOT/'asset-registry.json');p.add_argument('--cache',type=Path,default=ROOT/'cache');p.add_argument('--output',type=Path);p.add_argument('--audit',type=Path);p.add_argument('--plan-only',action='store_true');p.add_argument('--max-new-frames',type=int,default=120);a=p.parse_args()
 begin=time.monotonic();reg=json.loads(a.registry.read_text());r=json.loads(a.recipe.read_text());validate(reg,r)
 source=a.source.resolve();before=sha(source)
 if before!=reg['asset_library']['sha256']:raise ValueError('Source library digest mismatch')
 a.cache=a.cache.resolve()
 version=subprocess.check_output(['blender','--version'],text=True).splitlines()[0];renderer=sha(ROOT/'render_shot.py')
 planned=plan(reg,r,a.cache,before,renderer,version,a.max_new_frames)
 if a.plan_only:
  print(json.dumps(planned,indent=2))
  if not planned['within_budget']:raise SystemExit(2)
  return
 if not planned['within_budget']:raise ValueError(f"Render budget exceeded: {planned['new_frames_required']} new frames > {a.max_new_frames}; no rendering started")
 if a.output is None or a.audit is None:p.error('--output and --audit are required unless --plan-only')
 a.output=a.output.resolve();a.audit=a.audit.resolve()
 if len({a.output,a.audit,source,a.recipe.resolve(),a.registry.resolve()})!=5:raise ValueError('Outputs must be distinct from each other and all inputs')
 if any(x.is_relative_to(a.cache) for x in (a.output,a.audit)):raise ValueError('Outputs cannot overwrite the shot cache')
 a.cache.mkdir(parents=True,exist_ok=True);a.output.parent.mkdir(parents=True,exist_ok=True)
 records=[];parts=[];generated=0;hits=0
 for shot in r['shots']:
  c=reg['clips'][shot['clip']]
  spec,key,expect=shot_spec(reg,r,shot,before,renderer,version);n=spec['frame_count']
  cached=a.cache/(key+'.mp4');meta=a.cache/(key+'.json')
  cached_ok=cache_valid(a.cache,key,expect)
  if cached_ok:hits+=1
  else:
   if generated+n>a.max_new_frames:raise RuntimeError('Cache changed after preflight; remaining frame budget exceeded')
   with tempfile.TemporaryDirectory(dir=a.cache) as td:
    wd=Path(td);spec['frame_dir']=str(wd/'frames');(wd/'spec.json').write_text(json.dumps(spec));log=wd/'blender.log'
    with log.open('w') as f:res=subprocess.run(['blender','-b',str(source),'-t','4','--python',str(ROOT/'render_shot.py'),'--',str(wd/'spec.json')],stdout=f,stderr=subprocess.STDOUT)
    if res.returncode or 'PIPELINE_RENDER_OK' not in log.read_text():raise RuntimeError(log.read_text()[-4000:])
    tmp=wd/'shot.mp4';command(['ffmpeg','-y','-v','error','-framerate',str(r['fps']),'-i',str(wd/'frames'/'%04d.png'),'-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-movflags','+faststart',str(tmp)])
    if probe(tmp)!=expect:raise RuntimeError('Shot format mismatch')
    shutil.move(tmp,cached);meta.write_text(json.dumps({'sha256':sha(cached),'frames':n}))
   generated+=n
  parts.append(cached);records.append({'shot':shot['id'],'clip':shot['clip'],'frames':n,'cache_hit':cached_ok,'sha256':sha(cached),'actions':c['bindings']})
 with tempfile.TemporaryDirectory(dir=a.cache) as td:
  listing=Path(td)/'concat.txt';listing.write_text(''.join(f"file '{p.as_posix()}'\n" for p in parts))
  tmp=Path(td)/'assembled.mp4';command(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(listing),'-map','0:v:0','-c','copy','-movflags','+faststart',str(tmp)])
  expected=(r['width'],r['height'],sum(x['frames'] for x in records),f"{r['fps']}/1")
  if probe(tmp)!=expected:raise RuntimeError(f'Final format mismatch {probe(tmp)} != {expected}')
  shutil.move(tmp,a.output)
 if sha(source)!=before:raise RuntimeError('Source changed')
 audit={'status':'PASS: deterministic technical preview only','recipe':r['id'],'source_sha256':before,'source_unchanged':True,'source_action_count':reg['asset_library']['action_count'],'shots':records,'preflight':planned,'frames_rendered':generated,'cache_hits':hits,'output_frames':expected[2],'output_seconds':expected[2]/r['fps'],'output_sha256':sha(a.output),'wall_seconds':round(time.monotonic()-begin,3),'image_generations':0,'production_eligible':False,'limitations':['hard cuts only, no continuous transitions','technical proxy geometry, no approved photoreal assets or final audio','no actual ChatGPT usage meter; frame/cache counts are measured proxies']}
 a.audit.write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit))
if __name__=='__main__':main()
