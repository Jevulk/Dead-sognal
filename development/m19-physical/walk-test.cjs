const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),path=require('path');
const src=fs.readFileSync(path.join(__dirname,'walk.html'),'utf8').split('<script>')[1].split('</script>')[0];
const stub={getContext:()=>({}),textContent:''};
let sandbox={document:{getElementById:()=>stub,querySelectorAll:()=>[]},performance:{now:()=>0},requestAnimationFrame:()=>{},addEventListener:()=>{},window:{},Math};vm.runInNewContext(src,sandbox);
const t=sandbox.window.metricTest;assert(t.walkable(-55,-15));assert(t.walkable(-48,-15));assert(!t.walkable(-48,-22));assert(!t.walkable(100,9));assert(t.walkable(100,0));assert(t.walkable(213,-12));assert(!t.walkable(213,-16));assert(!t.walkable(-30,-9));assert(t.ray(0)[0]>0);t.move(1,0);assert.equal(t.state().x,-54);assert(t.walkable(222.75,-8.9));assert(!t.walkable(223.77,-8.9));assert(!t.walkable(221.4,-7.7));console.log('13 metric walkthrough checks passed');
