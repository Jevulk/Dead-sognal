from pathlib import Path
from hashlib import sha256
import json
root=Path(__file__).parent
base=root.parent/'m19-map/index.html'
assert sha256(base.read_bytes()).hexdigest()=='c5a2008bf51fe6495d7be098677acec11bbc99e0add771da1e04ded5df930c06'
s=base.read_text()
def change(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
change('carrier:false,completed:false','carrier:false,carrierJournal:null,eliHistory:"unknown",workerBriefed:false,completed:false')
recognition=["Eli: Jack?","Jack: Look at you.","Eli: I was eight when we met.","Jack: I remember.","Eli: Walter's been showing me how all this works.","Jack: He's a pretty good teacher.","Walter: Don't tell him that.","Eli: Too late."]
extra={
'recognized':recognition,
'introduction':["Walter: Jack, this is Eli. He's been helping me out.","Eli: Walter's been showing me how all this works.","Jack: He's a pretty good teacher.","Walter: Don't tell him that.","Eli: Too late."],
'workerBrief':["Worker A: They don't know we've got it ready. We don't know if they can take it.","Jack: How long's it been like this?","Worker A: Long enough that nobody wants to promise anything anymore."],
'inspection':["Walter: We kept the water moving. Never got the two banks talking again.","Jack: So the dam still works?","Walter: Parts of it. Keeping it running and getting people working together are two different problems.","Jack: What do you need?","Walter: A way for both sides to hear each other. Then we can start fixing the rest.","Jack: I remember seeing the smoke from Brookhaven.","Walter: The dam stayed up. We kept the local systems going. Everything else was a patch job.","Jack: And if we reconnect it, the Ascended can use it too.","Walter: Could. So can everyone waiting on those supplies.","Jack: Then let's make it work."]}
change('const objectives=', 'Object.assign(scenes,'+json.dumps(extra)+');\nconst objectives=')
change("function beginDialogue(id,next){s.dialogue={id,index:0,next};say(scenes[id][0])}", """function sceneLines(id){if(id==='supplies'&&s.eliHistory==='helped')return [scenes.supplies[0],"Eli: When we met, my mom was scared. I was too.","Eli: I never said thank you.","Jack: You were eight. You didn't have to.","Eli: I know. I just wanted to.",...scenes.supplies.slice(2)];return scenes[id]}
function setEliHistory(v){if(s.committed||!['home','travel'].includes(s.stage)||!['helped','met','unknown'].includes(v))return false;s.eliHistory=v;return true}
function beginDialogue(id,next){s.dialogue={id,index:0,next};say(sceneLines(id)[0]);if(id==='farewell'){s.carrier=true;s.carrierJournal={source:'Refuge',status:'authored carrier reference received',identifier:null,destination:null};save()}}""")
change("if(d.index+1<scenes[d.id].length){d.index++;say(scenes[d.id][d.index]);return} s.dialogue=null;s.stage=d.next;", "const lines=sceneLines(d.id);if(d.index+1<lines.length){d.index++;say(lines[d.index]);return} if(d.id==='farewell'&&!(s.link&&s.supply&&s.carrier&&Object.values(s.protected).every(Boolean)))return;s.dialogue=null;s.stage=d.next;")
change("if(d.id==='supplies'){s.supply=true;s.carrier=true;save()}", "if(d.id==='workerBrief'){s.workerBriefed=true}if(['recognized','introduction'].includes(d.id))save();if(d.id==='inspection'){s.warningIndex=0;s.encounterElapsed=0;save();timer=0}if(d.id==='supplies'){s.supply=true;save()}")
change("case'travel':if(near(spots.walter)){s.committed=true;s.stage='talk';say('Walter: We kept the water moving. Never got the two banks talking again.');save()}break;", "case'travel':if(near(spots.walter)){s.committed=true;s.stage='talk';beginDialogue(s.eliHistory==='unknown'?'introduction':'recognized','talk');save()}else if(!s.workerBriefed&&near(spots.workerA)){beginDialogue('workerBrief','travel')}break;")
change("case'talk':if(near(spots.walter)){say('Jack: And if we reconnect it, the Ascended can use it too. Walter: Could. So can everyone waiting on those supplies.');s.stage='warning';s.warningIndex=0;s.encounterElapsed=0;save();timer=0}break;", "case'talk':if(near(spots.walter)){beginDialogue('inspection','warning')}break;")
change("s.link&&s.supply&&s.carrier&&Object.values(s.protected).every(Boolean)){beginDialogue('farewell','done')", "s.link&&s.supply&&Object.values(s.protected).every(Boolean)){beginDialogue('farewell','done')")
change("+'/5.';$('notes')", "+'/5.';if(s.carrierJournal)$('journal').textContent+=' · Refuge reported a carrier match; identifier and destination not specified in this prototype.';$('notes')")
change("window.m19test={state:", "window.m19test={setEliHistory,sceneLines:id=>copy(sceneLines(id)),state:")
# Descriptive terminology: transport vehicle distinct from onboard recorder.
change("Walter: Refuge has a match. A carrier ID.", "Walter: Refuge found a match. One of the medical transports.")
change("Jack: They know where it's going?", "Jack: Do they know where it's headed?")
change("Walter: Not yet. They've got the number. They want to talk to you.", "Walter: Not yet. They've confirmed the vehicle's identification. They want to talk to you.")
change("Confirm the carrier lead and say goodbye", "Confirm the medical transport lead and say goodbye")
change("Mission complete · Follow the carrier lead", "Mission complete · Follow the medical transport lead")
change("Mission complete — return to Refuge and follow the carrier lead.", "Mission complete — return to Refuge and follow the medical transport lead.")
change("authored carrier reference received", "authored medical transport reference received")
change("Refuge reported a carrier match; identifier and destination not specified in this prototype.", "Refuge identified a medical transport vehicle; identification number and destination not specified in this prototype.")
(root/'index.html').write_text(s)
