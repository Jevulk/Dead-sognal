// Re-run exact R14 metric mission tests against R16 candidate collision overlay.
const fs=require('node:fs'),path=require('node:path'),Module=require('node:module');
const file=path.join(__dirname,'test.cjs');
let source=fs.readFileSync(path.join(__dirname,'../m19-vertical-slice/test.cjs'),'utf8');
const marker="const geom=require('../m19-physical/geometry.json');";
if(!source.includes(marker))throw Error('canonical test harness changed');
source=source.replace(marker,marker+`
const candidate=require('./candidate.json');for(const p of candidate.footprints){const [a,b,c,d]=p.rect;eq(t.walkable((a+c)/2,(b+d)/2),false);eq(t.walkable(c+.65,(b+d)/2),true)}
for(const p of Object.values(candidate.required_locations))eq(t.walkable(...p),true);`);
const m=new Module(file,module);m.filename=file;m.paths=module.paths;m._compile(source,file);
