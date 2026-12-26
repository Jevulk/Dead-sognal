"""Check the recovered atlas source and its coordinate/mission consumers without claiming world calibration."""
import hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def digest(data):return hashlib.sha256(data).hexdigest()
def check(root=ROOT):
    errors=[]
    g=json.loads((root/'ashford_geography.json').read_text())
    a=g['atlas'];p=a['pins'];w,h=g['canvas']
    original={k:a[k] for k in ('pins','roadWaypoints','sceneRoutes','assetHashes','canvas')}
    if digest(json.dumps(original,ensure_ascii=False,separators=(',',':')).encode())!=a['geographyRevision']:errors.append('Geography revision does not match spatial data')
    if [w,h]!=[780,520] or a['canvas']!=g['canvas']:errors.append('Artwork frame mismatch')
    for k,v in p.items():
        if not (0<=v[0]<=w and 0<=v[1]<=h and g['localCoordinates'][k]['coordinates']==v[:2]):errors.append('Pin mismatch '+k)
    for name,k in a['aliases'].items():
        if g['coordinates'].get(name)!=p[k][:2]:errors.append('Alias mismatch '+name)
    for route,points in a['roadWaypoints'].items():
        if any(k not in p for k in route.split()):errors.append('Unknown road endpoint '+route)
        for pair in points.split():
            x,y=map(float,pair.split(','))
            if not (0<=x<=w and 0<=y<=h): errors.append('Waypoint out of bounds '+route)
    for scene in a['sceneRoutes']:
        if any(k not in p for k in scene['pins']):errors.append('Unresolved historical scene pin '+str(scene['atlasScene']))
    for name,meta in a['assetHashes'].items():
        f=root/'atlas-art'/name
        if not f.exists() or digest(f.read_bytes())!=meta['sha256']:errors.append('Artwork mismatch '+name)
    continuity=json.loads((root/'mission_continuity.json').read_text())
    if continuity.get('geography',{}).get('revision')!=a['geographyRevision']:errors.append('Storyline geography revision mismatch')
    by_id={m['id']:m for m in continuity['missions']}
    for route in g['approvedRouteTopology']:
        if route['route']!=by_id[route['mission']]['route'] or route['pins']!=[a['aliases'].get(n) for n in route['route']] or any(k not in p for k in route['pins']):errors.append('Approved route drift '+str(route['mission']))
    return errors
if __name__=='__main__':
    errors=check()
    print('\n'.join(errors) if errors else 'Recovered atlas spatial source, artwork, route references and storyline revision match; semantic/rendered closure remains pending.')
    raise SystemExit(bool(errors))
