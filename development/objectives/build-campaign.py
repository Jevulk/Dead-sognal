"""Source-backed objective planning inventory; does not enable unverified gameplay."""
import json
from pathlib import Path
p=Path(__file__).parent
continuity=json.loads((p.parent/'mission_continuity.json').read_text())
missions={m['id']:m for m in continuity['missions']}
# Columns: mission | recovered scene | working HUD action (or exact approved string) |
# semantic success gate, not an implemented event | known anchor or blank | status.
# Cinematics have no displayed text. Optional rows never enter main sequence.
raw="""1|M01-S01||Breakfast cinematic ends; control returned||cinematic
1|M01-S02|Get ready to leave|Work keys and jacket picked up; knock occurs once|Home|approved
1|M01-S03|Answer the front door|Porch exchange completed; Claire and Emma emerge|Home|approved
1|M01-S04|Head to your truck|Jack reaches approved truck interaction area|Home|approved
1|M01-S04|Enter your truck|Driver door interaction begins departure|Home|approved
1|M01-S05||Departure and hospital arrival completed; control returned||cinematic
2|M02-E01|Meet Claire and Emma at the hospital entrance|Reach the covered entrance with family|Hospital|draft
2|M02-E02|Accompany Claire and Emma upstairs|Required stair exchange and climb completed||draft
2|M02-E03|Accompany Emma to her examination|Required exam-room interaction and scene conclude||draft
2|M02-E04|Leave the hospital|Exterior departure and existing clues established|Hospital|draft
3|M03-E01|Respond to the crossing service call|Dispatch request received; arrive at crossing|Crossing|draft
3|M03-E02|Repair the crossing unit|Repair and required tracking check succeed|Crossing|draft
3|M03-E03|Report the service repair|Dispatch sign-off completed||draft
4|M04-E01|Finish the service route|Service work route completed|Work|recovered_exact
4|M04-E02|Return to your truck|Last cabinet serviced and dispatch call received||draft
4|M04-E03|Speak with Claire|Call and permitted redial sequence complete||draft
4|M04-E04|Help the woman reach safety|Cart released; woman safe; control returns||draft
4|M04-E05|Return to the crossing|Truck parked at existing CPA bay|Crossing|draft
5|M05-E01|Reach the Mercer residence|Containment barrier assessed; override refused|Home|recovered_handoff
5|M05-E02|Check the crossing controls|Diagnostic and dispatch checks completed; access exposed|Crossing|draft
5|M05-E03|Find a way past the crossing|Traverse permitted maintenance route without requiring fire||draft
5|M05-E04|Reach the Mercer residence|Reach driveway and transfer to M06|Home|draft
6|M06-E01|Look for Claire and Emma at home|Required home evidence inspected; no mandatory upstairs sweep|Home|draft
6|M06-E02|Investigate the evacuation notice|Bay lead established and retained|Home|draft
6|M06-E03|Reach the hospital|Family car located; hospital approach complete|Hospital|draft
6|M06-E04|Find the correct departure record|Unique Route 12 stub matched and secured|Bay|draft
7|M07-E01|Find the Route 12 dispatch record|Correct depot stamp matched; gain access|Depot|recovered_handoff
7|M07-E02|Restore local dispatch power|Local relay and printer working; regional link dark|Depot|draft
7|M07-E03|Listen to the recovered radio message|Optional first listen/reply or skip; cannot recover destination||optional
7|M07-E04|Compare the Route 12 records|Correct route/date and amendment identified; paper secured|Depot|draft
7|M07-E05|Check the blocked route|Obstruction confirmed and recovery crew lead established||draft
7|M07-E06|Approach the shelter entrance to meet Eli and his mother|Jack reaches exterior entrance and is close enough to both|Shelter|prototype
7|M07-E06|Speak with Eli and his mother|Opening two lines completed; escort begins|Shelter|prototype
7|M07-E06|Help Eli and his mother reach safety|Jack and both characters physically arrive sheltered|Shelter|prototype
7|M07-E06|Speak with Eli|Complete approved farewell dialogue|Shelter|prototype
7|M07-E06|Return to the loading door when ready to rest|Jack returns to open loading door and initiates rest conversation|Shelter|prototype
7|M07-E06|Arrange to stay with the recovery crew|Rest dialogue completed; pre-rest checkpoint recorded|Shelter|prototype
7|M07-E06||Overnight recovery ends and south service door exposed; lanes remain blocked||cinematic
7|M07-E06|Confirm the recovery crew's progress|Dawn line completed; distinct dawn checkpoint and required history committed|Shelter|prototype
8|M08-E01|Continue through the exposed south service door|CPA access and genuine officer rescue completed|Shelter|draft
8|M08-E02|Open the maintenance walk|Gate repair succeeds; pedestrian route stays open||draft
8|M08-E03|Get past the fighting below|Finite encounter resolved by permitted approach||draft
8|M08-E04|Identify the receiving location|Match district and receiving code; only then reveal Annex||draft
8|M08-E05|Investigate the intake records|Claire signature and night-paper lead established|Annex|draft
8|M08-E06|Find Route 12's bus|Bus inspected; corrected papers and driver lead secured|Yard|draft
8|M08-E07||Yard exit reached at source handoff; M09 active||transition
9|M09-E01|Compare the corrected intake list with Claire's handoff|Read Emma correction; van lead not confirmed family location|Annex|recovered_handoff
9|M09-E02|Follow up on the dispatch record|Missing audio cannot be recovered; volunteer lead obtained||draft
9|M09-E03|Speak with the volunteer|Witness and offered ride established||draft
9|M09-E04|Continue toward the next lead|Civilian refusal honored; no forced pickup||draft
9|M09-E05|Help the officer reach safety|Reciprocal rescue performed by player||draft
9|M09-E06|Investigate the outbound record|Rail shelter lead obtained; no facility location established||draft
10|M10-E01|Investigate the transfer index|Transfer-index assistance completed||draft
10|M10-E02|Speak with Maya|Count evidence established; not Mercer identification||draft
10|M10-E03|Return home and review the evidence|Home return and evidence wall progress committed|Home|draft
11|Relief operations center|Investigate the relief operation|Source scene outcome and exact trigger require recovery||review
11|Receiving center|Continue the receiving-center investigation|Source scene outcome and exact trigger require recovery||review
11|Receiving-center records station|Examine the receiving records|Source scene outcome and exact trigger require recovery||review
11|Receiving-center administrative area|Investigate the administrative area|Source scene outcome and exact trigger require recovery||review
11|Outside receiving center|Continue the investigation|Source exit/handoff requires recovery||review
12|Mercer residence / evidence wall|Review the evidence at home|Source scene outcome and exact trigger require recovery|Home|review
12|Corridor conflict|Continue along the corridor|Source encounter outcome and trigger require recovery||review
12|Freight yard investigation|Investigate the freight yard|Source scene outcome and exact trigger require recovery||review
12|Missing records|Investigate the missing records|Source evidence commit gate requires recovery||review
12|Departure|Leave the freight yard|Source departure trigger requires recovery||review
12|Cinematic home return||Home return cinematic completes and next control restores||cinematic
13|M13-E01|Reach the railway collection point|Required travel complete; exact route unresolved||draft
13|M13-E02||Personal betrayal cinematic ends; encounter checkpoint active||cinematic
13|M13-E03|Escape the extraction area|Avoid death/unintended capture; applicable critical gate succeeds||draft
13|M13-E04|Reach the survivors|Guardian shields civilians; rescue/extraction progression verified||draft
13|M13-E05|Return to Refuge|Evacuate to safety; approved home transition follows|Rail|draft
14|M14-E01|Travel to Refuge|Reach Refuge|Rail|draft
14|M14-E02|Investigate the new lead|Secure verified evidence; exact source and trigger remain pending||review
14|M14-E03|Return home|Home arrival; preserve committed progress|Home|draft
15|Three-civilian rescue|Protect the three civilians|All three survive; reach evacuation gate||draft
15|Jammed maintenance gate repair|Repair the maintenance gate|Gate cleared and functional||draft
15|Evacuation|Escort the civilians to safety|All civilians safely evacuated||draft
15|HAVEN intervention||Intervention follows safe evacuation; no premature reveal||transition
15|Cinematic home return||Home transition completes||cinematic
16|M16-E01|Infiltrate Fort Resolute|Enter HQ through permitted access; Site Zero remains blocked|Fort|draft
16|M16-E02|Recover the six research recordings|All six required records acquired||draft
16|M16-E03||Definitive recognition precedes Ellis deployment; control/handoff restored||transition
17|M17-E01|Continue to Blackwood Forest|Approved Fort–Refuge–Interchange route and Ethan beats complete|Forest|draft
17|M17-E02|Repair Blackwood Service Bridge|Required permanent repair and crossing verified||draft
17|M17-E03|Return to Refuge with Ethan|Ethan safe at Refuge; approved home transition follows|Rail|draft
18|M18-E01|Travel to Refuge|Seasonal home transition complete; reach Refuge|Rail|draft
18|M18-E02|Escort the medical transport|Protect convoy, clear obstructions and repair Cedar Guardian; escort complete|Cedar|draft
18|M18-E03|Secure the hospital approach|Medical transport protected at holding position; grounds cleared||draft
18|M18-E04|Protect the medical delivery|Personnel and delivery safe; persistent medical traffic established||draft
18|M18-E05||Approved defining alliance cinematic ends; next objective available||cinematic
19|S01|Answer Walter’s radio call|Residence radio dialogue complete|Home|draft
19|S01|Meet Walter at Hawthorne Dam|Reach Walter and initiate dialogue|Dam|draft
19|S02|Inspect the dam with Walter|Inspection progresses into Watcher warning; preserve interrupted lines|Dam|draft
19|S03|Protect Walter and Eli|Threat cleared and protected people physically sheltered; postbattle and supervised handoff completed|Dam|draft
19|S04|Repair Dam Communications|Player solves terminal; both banks acknowledge communications|Dam|approved
19|S05|Confirm supplies and speak with Walter|Supply readiness verified and farewell completed|Dam|draft
20|M19 completion handoff|Return to Refuge|M19 acknowledged completion; arrive Refuge for corroboration|Rail|recovered_handoff
"""
nodes=[];counts={}
for line in raw.strip().splitlines():
 mid,scene,text,success,anchor,status=line.split('|');mid=int(mid)
 counts[mid]=counts.get(mid,0)+1;oid=f'M{mid:02}-O{counts[mid]:02}'
 n={'id':oid,'mission':mid,'scene':scene,'text':text or None,'successEvidence':success,'status':status,'mode':'optional' if status=='optional' else 'cinematic' if status=='cinematic' else 'transition_unverified' if status=='transition' else 'review_only','source':missions[mid]['source'] if mid in missions and 'source' in missions[mid] else 'development/mission_continuity.json','marker':{'anchor':anchor or None,'visibility':'current_known_only' if anchor else 'none_until_verified'},'runtime':'not_integrated'}
 if mid==7 and scene=='M07-E06':
  n['runtime']='isolated_rehearsal';n['mode']='cinematic' if status=='cinematic' else 'playable'
 if mid==8 and scene=='M08-E01':n['runtime']='handoff_preview_only'
 if mid==19:n['runtime']='isolated_rehearsal';n['mode']='playable'
 if mid==19 and scene=='S04':n['marker']['visibility']='discovery_gated_existing_dam_ring'
 if mid==20:n['source']='development/M19_M20_TRANSITION_LOCK.md; development/mission_continuity.json';n['runtime']='handoff_only'
 nodes.append(n)
main=[n for n in nodes if n['mode']!='optional']
for i,n in enumerate(main):
 n['activationAfter']=main[i-1]['id'] if i else None
 n['next']=main[i+1]['id'] if i+1<len(main) else None
 n['completionEvent']=n['id']+':success' # planned binding, not a generated gameplay event
 for k in ['failurePolicy','knowledgeGate']:
  n[k]='Per approved mission-specific checkpoint, knowledge and discovery rules; unresolved details remain blocked.'
for n in nodes:
 if n['mode']=='optional':n.update(activationAfter=None,next=None,completionEvent=None,knowledgeGate='Optional transcript only; no destination from replay.',failurePolicy='Does not block main objective.')
out={'schema':1,'status':'source-backed working campaign objective sequence; only explicitly recorded wording approved; full production not integrated','source':'development/mission_continuity.json','rules':['One main objective, always pinned during gameplay.','Advance only on actual successful authored event; free roam and objective tracking do not complete objectives or create checkpoints.','Main objective and its known location survive save, reload, seasonal transitions and free roaming.','One optional selected side objective beneath main; untracking never clears main.','Only current known markers; no future objectives, hidden destinations or solutions.','Cinematics hide objective HUD; next playable objective resumes on valid exit.','Mission-specific commitment, protection, escort and checkpoint rules supersede unrestricted exploration.'],'missionChain':[{'mission':i,'title':missions[i]['title'] if i in missions else 'Against All Odds (handoff only)','entry':next(n['id'] for n in main if n['mission']==i),'exit':next(n['id'] for n in reversed(main) if n['mission']==i),'nextMission':i+1 if i<20 else None} for i in range(1,21)],'nodes':nodes,'pendingBeyondM20Entry':'M20 later evidence sequence and M21 immediate facility deduction/next mission require source reconciliation; M22+ final mission definitions not verified. No invented objectives, identifiers or locations.'}
(p/'campaign.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
