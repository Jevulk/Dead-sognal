// Render actual R20 canvas at real mission checkpoints via local native canvas, not browser screenshot.
const fs=require('node:fs'),path=require('node:path'),Module=require('node:module');
let source=fs.readFileSync(path.join(__dirname,'../m19-vertical-slice/test.cjs'),'utf8');
function rep(a,b){if(!source.includes(a))throw Error(a);source=source.replace(a,b)}
rep("const nodes=new Map();","const {createCanvas}=require('@napi-rs/canvas'),surface=createCanvas(900,465),renderContext=surface.getContext('2d');const nodes=new Map();");
rep("getContext:()=>new Proxy({},{get:()=>noop})","getContext:()=>renderContext");
rep("const state=t.state;","const state=t.state;const rawPlace=t.placeToken,rawRotate=t.rotateToken;function finishContact(fn,...args){let ok=fn(...args);if(ok)t.powerTick(1500);return ok}t.placeToken=i=>finishContact(rawPlace,i);t.rotateToken=()=>finishContact(rawRotate);function advancePresence(n){for(let i=0;i<n;i++)t.presenceTick(.05)}function capture(name){vm.runInContext('paint()',sandbox);fs.writeFileSync(path.join(__dirname,name+'.png'),surface.toBuffer('image/png'))}");
rep("t.action();for(let i=0;i<6;i++)t.warnStep();", "capture('01-workshop');t.action();for(let i=0;i<6;i++)t.warnStep();advancePresence(30);capture('02-evacuation');");
rep("for(let e of t.roster){go(e.x,e.y);t.action()}","for(let e of t.roster){go(e.x,e.y);advancePresence(200);if(e===t.roster[0])capture('03-powerhouse');t.action()}");
rep("go(...t.positions.shelter);t.action();finish();","go(...t.positions.shelter);advancePresence(500);t.action();advancePresence(10);capture('04-shelter');finish();");
rep("go(...t.positions.plaque);eq(state().notice,true);","go(100,0);advancePresence(200);capture('05-crest');go(...t.positions.plaque);eq(state().notice,true);");
rep("go(...t.positions.relay);eq(t.hint('normal')!==null,true);","go(...t.positions.relay);advancePresence(400);capture('06-relay');eq(t.hint('normal')!==null,true);");
rep("go(...t.positions.forecourt);t.action();eq(state().carrier,false);finish();","go(...t.positions.forecourt);advancePresence(700);t.action();advancePresence(20);capture('07-return');eq(state().carrier,false);finish();");
const file=path.join(__dirname,'review.cjs'),m=new Module(file,module);m.filename=file;m.paths=module.paths;m._compile(source,file);
