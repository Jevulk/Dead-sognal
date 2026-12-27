#!/usr/bin/env python3
"""CPS-001: cheap review plan, preview cap, explicit final render/release gates. Standard library + ffmpeg/ffprobe."""
import argparse, json, hashlib, pathlib, subprocess, sys
P=pathlib.Path

def read(p):return json.loads(P(p).read_text())
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def validate(s,manifest=None):
    errors=[]
    def check(ok,msg):
        if not ok:errors.append(msg)
    check(s['decision']=='CPS-001','decision mismatch')
    p=s['preview'];check(0<p['width']<=1280 and 0<p['height']<=720 and p['width']%2==0 and p['height']%2==0 and 0<p['fps']<=30 and 0<p['duration_s']<=15,'preview exceeds capped dimensions, fps or duration')
    check(p['budget_usd']==0,'preview must be zero cost')
    check(s['final']['width']==3840 and s['final']['height']==2160,'final UHD setting inconsistent')
    check(s['scale']['same_ground_plane'] is True,'common ground plane required')
    check(s['scale']['reference'] and not s['scale']['approved_dimensions'],'do not certify provisional dimensions')
    r=s['scale']['watcher_extended_m']/s['scale']['jack_standing_m'];check(.90<=r<=1.10,'provisional Watcher/standing-human ratio outside visual reference tolerance')
    check(s['scale']['van_height_m']>s['scale']['watcher_extended_m'],'van must exceed calibrated Watcher height for this setup')
    check(s['release']['audience']=='private' and s['release']['external_approved'] is False,'external release not authorized by this workflow')
    check(len(s['quality_checks'])>=8,'missing checks')
    if manifest:
        ids={a['id'] for a in manifest['assets']};check(set(s['assets'])<=ids,'unknown shot asset')
    for g in ('composition','motion','final_review'):
        v=s['gates'][g];check(v['status'] in ('pending','approved','rejected'),'invalid gate '+g)
        if v['status']=='approved':check(bool(v.get('approval_ref')) and bool(v.get('artifact_sha256')) and len(v['artifact_sha256'])==64 and all(c in '0123456789abcdef' for c in v['artifact_sha256']),'approved gate missing explicit evidence/hash '+g)
    return errors

def final_gate(s):
    return all(s['gates'][k]['status']=='approved' and s['gates'][k].get('approval_ref') and s['gates'][k].get('artifact_sha256') for k in ('composition','motion'))

def preview(s,source,out):
    p=s['preview'];source=P(source);out=P(out)
    if source.resolve()==out.resolve():raise ValueError('source overwrite forbidden')
    if out.exists():raise ValueError('output already exists; choose a new revision path')
    out.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-n','-i',str(source),'-t',str(p['duration_s']),'-vf',f"scale={p['width']}:{p['height']}:force_original_aspect_ratio=decrease,pad={p['width']}:{p['height']}:(ow-iw)/2:(oh-ih)/2,drawtext=text=PRIVATE CONCEPT PREVIEW - NOT GAMEPLAY:fontcolor=white:fontsize=12:x=10:y=h-th-10",'-r',str(p['fps']),'-c:v','libx264','-preset','veryfast','-crf','23','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',str(out)],check=True)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)]));v=next(x for x in probe['streams'] if x['codec_type']=='video');assert v['width']==p['width'] and v['height']==p['height']
    subprocess.run(['ffmpeg','-v','error','-i',str(out),'-f','null','-'],check=True)
    return {'resolution':[v['width'],v['height']],'duration':float(probe['format']['duration']),'sha256':sha(out),'audio':any(x['codec_type']=='audio' for x in probe['streams']),'status':'technical preview verified; visual approval pending'}

def main():
    a=argparse.ArgumentParser();a.add_argument('action',choices=['validate','plan','preview','final-check']);a.add_argument('--shot',required=True);a.add_argument('--manifest');a.add_argument('--source');a.add_argument('--out');args=a.parse_args();s=read(args.shot);m=read(args.manifest) if args.manifest else None;e=validate(s,m)
    if e:print(json.dumps({'status':'invalid','errors':e},indent=2));return 1
    if args.action=='final-check':
        print(json.dumps({'final_allowed':bool(final_gate(s)),'note':'approval evidence required for both composition and motion; no automatic generation or release'}));return 0 if final_gate(s) else 3
    if args.action=='preview':
        if not args.source or not args.out:a.error('preview requires --source and --out')
        print(json.dumps(preview(s,args.source,args.out),indent=2));return 0
    print(json.dumps({'status':'valid','shot':s['shot_id'],'final_allowed':bool(final_gate(s)),'next_gate':next((k for k,v in s['gates'].items() if v['status']!='approved'),'none'),'checks':s['quality_checks']},indent=2));return 0
if __name__=='__main__':sys.exit(main())
