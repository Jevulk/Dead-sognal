"""Build isolated V2 from unchanged V1 and dialogue registry. Run from anywhere."""
import json
from pathlib import Path
p=Path(__file__).parent
base=p.parent/'m19-graybox'/'index.html'
s=base.read_text()
d=json.loads((p/'dialogue.json').read_text())
def replace(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b,1)
replace("R6 interaction graybox","R6 dialogue rehearsal V2")
replace("warningIndex:0}}","warningIndex:0,dialogue:null,localTest:false}}")
replace("line:'Walter (radio): Jack, you copy? We need both banks talking again.'","line:'Incoming radio call from Walter.'")
replace("const warnings=", "const scenes="+json.dumps(d['scenes'],ensure_ascii=False)+";\nconst warnings=")
replace("puzzle:'Match both station identifiers',return:","puzzle:'Match both station identifiers',ack:'Confirm the two-way test link',return:")
replace("function action(){if(s.failed||s.completed)return;switch(s.stage){", """function beginDialogue(id,next){s.dialogue={id,index:0,next};say(scenes[id][0])}
function advanceDialogue(){const d=s.dialogue; if(!d)return; if(d.index+1<scenes[d.id].length){d.index++;say(scenes[d.id][d.index]);return} s.dialogue=null;s.stage=d.next;
if(d.id==='bench')s.tag=true;if(d.id==='far')s.farTag=true;if(d.id==='ack'){s.localTest=false;s.link=true;save()}}
function action(){if(s.failed||s.completed)return;if(s.dialogue){advanceDialogue();update();return}switch(s.stage){""")
replace("case'home':say('Jack: I’ll come take a look. Walter: I’ll be in the workshop.');s.stage='travel';break;","case'home':beginDialogue('radio','travel');break;")
replace("case'after':if(near(spots.shelter)){say('Boy: You could’ve left. Jack: I wasn’t going to leave you two here. I need to get to the relay on the other bank. Boy: Walter showed me the station tags. I think I can help.');s.stage='tag'}break;","case'after':if(near(spots.shelter)){beginDialogue('postbattle','tag')}break;")
replace("case'tag':if(near(spots.walter)){s.tag=true;say('Boy: Bank A — circle with two bars. Jack: Good catch. I’ll check the other end.');s.stage='cross'}break;","case'tag':if(near(spots.walter)){beginDialogue('bench','cross')}break;")
replace("case'cross':if(near(spots.relay)){s.farTag=true;s.stage='puzzle';say('Worker B: We can hear our own set. Nothing from the other bank. Bank B plaque: triangle with three bars.');}break;","case'cross':if(near(spots.relay)){beginDialogue('far','puzzle')}break;")
replace("s.link=true;s.stage='return';say('Walter: There it is. Boy: Did our mark work? Jack: It did. Nice work. Worker B: We can hear them.');save();update();return true","s.localTest=true;s.stage='ack';beginDialogue('ack','return');update();return true")
replace("$('action').textContent=({home:","$('action').textContent=s.dialogue?'Continue dialogue':({home:")
replace("ctx.fillText('BANK A  ○ ═',180,121);ctx.fillText('BANK B  △ ≡',761,285);","ctx.fillText(s.tag?'BANK A  ○ ═':'BANK A · inspect',180,121);ctx.fillText(s.farTag?'BANK B  △ ≡':'BANK B · inspect',761,285);")
replace("function update(){ $('objective')", "function update(){ $('line').style.whiteSpace='pre-line';$('objective')")
# Visible journal on mobile, not only the map. Accessible text includes shape + bar count.
replace("+' · '+(s.link?'Link restored':'Link offline');", "+' · '+(s.localTest?'Local test only':s.link?'Link restored':'Link offline');$('journal').textContent=(s.tag?'BANK A: circle, two bars. ':'BANK A: not recorded. ')+(s.farTag?'BANK B: triangle, three bars.':'BANK B: not recorded.');")
replace('<p id="status"></p>','<p id="status"></p><h2>Field journal clues</h2><p id="journal"></p>')
(p/'index.html').write_text(s)
