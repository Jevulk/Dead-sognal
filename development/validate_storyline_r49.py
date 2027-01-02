"""Verify R48 reaffirmation, R49 proposal boundaries and unchanged recovered geography."""
import copy, hashlib, json
from pathlib import Path
P=Path(__file__).resolve().parent
def read(n):return json.loads((P/(n+'.json')).read_text())
def check(c,g):
 r=c['mission21PhysicalReviewR49'];a=r['ownerReaffirmation'];v=r['geographicReview'];b=r['candidateBeats'];f=g['facilityResolution']
 assert a['quote']=='Lock it in and proceed' and 'not approved' in a['scope'] and c['mission21RefinementsLockR48']['ownerReaffirmationR49']==a
 assert len(b)==10 and [x['id'] for x in b]==[f'R49-P{i:02}' for i in range(1,11)]
 approved='mission21PhysicalLockR50' in c
 assert r['candidateStatus']==('approved_R50' if approved else 'proposal_pending') and r['candidateIdsAreNotObjectiveIds'] and not r['productionApproved']
 assert all(x['approval']==('approved_R50' if approved else 'proposal_pending') and not x['executableObjective'] for x in b) and all(x is None for x in r['heldDetails'].values())
 assert v['activeAnchor']==f['position']==[658,177] and v['retiredAnchor']==f['retiredPosition']==[706,131] and v['siteZero']==f['siteZeroPosition']==[432,45]
 assert v['geometryRevision']==g['atlas']['geographyRevision'] and v['facilityResolutionRevision']==f['revision'] and v['sha256']==g['atlas']['assetHashes']['valley.webp']['sha256']
 assert v['productionMarkerReleaseBlocked'] and f['productionReleaseBlocked'] and not f['approachRoadVerified']
 assert v['newWaypointCoordinates'] is None and v['surveyedDistance'] is None and v['actualBuildingFootprint'] is None
 assert v['knownRoadReference'] in g['atlas']['roadWaypoints'] and v['missingRoadReference'] not in g['atlas']['roadWaypoints'] and 'Ash Lab' not in g['atlas']['roadWaypoints']
 assert ('owner-approved' if approved else 'owner resolution required') in v['status'] and 'SAME Helix installation' in v['recommendedResolution']
 assert 'E07 solved' in b[0]['precondition'] and 'physically' not in b[0]['recommendation'] and 'proximity' in b[1]['recommendation']
 assert 'patient' in b[2]['recommendation'] and 'service-door interlock' in b[3]['recommendation'] and 'Not M19 token puzzle' in b[3]['boundary']
 assert 'Not a floor plan' in b[4]['boundary'] and 'restrains him alive' in b[5]['recommendation']
 assert 'Voss secured alive' in b[6]['precondition'] and 'uninterrupted' in b[6]['recommendation']
 assert 'Reunion complete' in b[7]['precondition'] and 'separate E05/E06' in b[7]['recommendation'] and 'No early Dominion identity' in b[7]['boundary']
 assert 'named custodian' in b[8]['recommendation'] and 'No teleport' in b[8]['boundary']
 assert 'Jack/Emma/Claire' in b[9]['recommendation'] and 'No invented next mission number' in b[9]['boundary']
 return r
def validate():
 c=read('mission_continuity');g=read('ashford_geography');r=check(c,g);t=read('mission_acceptance_trace')['campaign_storyline_reconciliation_r49'];q=read('requirements')
 assert len(q['requirements'])==616 and all(x['status']=='blocked' for x in q['requirements'])
 assert next(x for x in q['approved_decisions'] if x['id']==r['ownerReaffirmation']['decisionId'])['requirement_ids']==t['requirements']
 assert t['candidateIds']==[x['id'] for x in r['candidateBeats']]
 graph=read('objectives/campaign')['nodes'];assert len(graph)==97 and next(x for x in graph if x['id']=='M20-O01')['next'] is None and not any(x['id'] in t['candidateIds'] for x in graph)
 assert read('asset_artifact_trace')['m21R49PhysicalReview']['noNewApprovedAsset'] and read('source_crosswalk_r38')['revision'] in ('R49','R50') and read('canon_sync_manifest')['gate_status']=='open'
 file=P/'atlas-art/valley.webp';assert hashlib.sha256(file.read_bytes()).hexdigest()==r['geographicReview']['sha256']
 for k,v in [('activeAnchor',[706,131]),('newWaypointCoordinates',[[1,2]]),('actualBuildingFootprint',[706,131]),('productionMarkerReleaseBlocked',False)]:
  bad=copy.deepcopy(c);bad['mission21PhysicalReviewR49']['geographicReview'][k]=v
  try:check(bad,g)
  except AssertionError:continue
  raise AssertionError('Unauthorized geometry accepted '+k)
 for i,k,v in [(0,'approval','approved'),(1,'executableObjective',True),(5,'recommendation','Execute Voss'),(6,'precondition','Voss escaped'),(7,'recommendation','E06 is E05')]:
  bad=copy.deepcopy(c);bad['mission21PhysicalReviewR49']['candidateBeats'][i][k]=v
  try:check(bad,g)
  except AssertionError:continue
  raise AssertionError('Unauthorized staging accepted '+str((i,k)))
 print('R49: R48 reaffirmed; verified original art and source placement issue; ten proposed scene beats; nine negative controls; 616 blocked requirements, 97 graph nodes unchanged.')
if __name__=='__main__':validate()
