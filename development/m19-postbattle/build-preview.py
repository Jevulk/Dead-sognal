from pathlib import Path
import hashlib
p=Path(__file__).resolve().parent;src=p.parent/'m19-living/index.html';html=src.read_text()
def rep(a,b):
 global html
 assert html.count(a)==1,(a[:100],html.count(a))
 html=html.replace(a,b)
rep('<title>DEAD SIGNAL | Both Banks Graybox</title>','<title>DEAD SIGNAL | Both Banks 3D Postbattle Study</title>')
rep('R20 living environment graybox','R21 3D postbattle study')
rep('</style>','\n#postbattleCanvas{width:100%;height:auto;display:none;background:#101719} #postbattleTools{display:none;gap:6px;flex-wrap:wrap;margin:8px 0} #postbattleTools button{min-height:44px}\n</style>')
rep('</canvas><div class="controls">','</canvas><canvas id="postbattleCanvas" width="900" height="465" aria-label="3D technical postbattle safe-room scene"></canvas><div id="postbattleTools"><button id="view3D" aria-pressed="false">3D safe-room view</button><button id="orbitLeft" aria-label="Orbit camera left">Camera left</button><button id="orbitRight" aria-label="Orbit camera right">Camera right</button></div><div class="controls">')
rep('</main><script>','</main><script src="asset.js"></script><script src="renderer.js"></script><script>')
rep('const reducedMotion=()=>','let postbattle=null,view3D=false,last3D=0;\nif(typeof createPostbattleRenderer==="function"&&typeof M19_3D_ASSET!=="undefined")postbattle=createPostbattleRenderer(M19_3D_ASSET, $("postbattleCanvas").getContext("2d"));\nfunction sync3D(){const available=!!postbattle&&postbattle.active(s);if(!available)view3D=false;$("postbattleTools").style.display=available?"flex":"none";$("postbattleCanvas").style.display=view3D?"block":"none";canvas.style.display=view3D?"none":"block";$("view3D").textContent=view3D?"Return to overhead view":"3D safe-room view";$("view3D").setAttribute("aria-pressed",String(view3D));$("orbitLeft").disabled=$("orbitRight").disabled=!view3D;}\nconst reducedMotion=()=>')
rep("presence.reset(s);timer=", "presence.reset(s);if(postbattle)postbattle.reset();view3D=false;timer=")
rep("presence.reset(s);checkpoint=null;", "presence.reset(s);if(postbattle)postbattle.reset();view3D=false;checkpoint=null;")
rep("function update(){ presence.tick(s,0,powerBusy());","function update(){ presence.tick(s,0,powerBusy());sync3D();")
rep("function paint(){","function paint(){\n if(view3D&&postbattle?.active(s)){let motion=presence.snapshot();if(motion.time-last3D>=.05||last3D===0){postbattle.render(s,motion,reducedMotion());last3D=motion.time}return;}\n if(view3D||postbattle?.active(s))sync3D();")
rep("$('environmentSound').onclick=()=>zoneAudio.toggle();","$('environmentSound').onclick=()=>zoneAudio.toggle();$('view3D').onclick=()=>{if(postbattle?.active(s)){view3D=!view3D;last3D=0;sync3D();paint()}};$('orbitLeft').onclick=()=>{if(view3D){postbattle.turn(-Math.PI/8);last3D=0;paint()}};$('orbitRight').onclick=()=>{if(view3D){postbattle.turn(Math.PI/8);last3D=0;paint()}};")
rep("presenceState:()=>presence.snapshot(),","presenceState:()=>presence.snapshot(),view3DState:()=>({active:view3D,available:!!postbattle&&postbattle.active(s)}),")
rep("if(s.repair)updateInteraction();","if(s.repair)updateInteraction();if(postbattle&&(view3D||s.stage==='after'))sync3D();")
# R20 own relative audio URL must resolve from new sibling folder.
rep("makeAudio('water-wind.mp3')","makeAudio('../m19-living/water-wind.mp3')")
(p/'index.html').write_text(html);print('R20 source SHA256',hashlib.sha256(src.read_bytes()).hexdigest())
