"""Design lock validation, not production acceptance."""
import copy,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent
def read(n):return json.loads((P/(n+'.json')).read_text())
def check(g,c):
 a=g['facilityArrivalR50'];f=g['facilityResolution'];r=c['mission21PhysicalReviewR49'];l=c['mission21PhysicalLockR50']
 assert a['revision']==hashlib.sha256(json.dumps({k:v for k,v in a.items() if k!='revision'},ensure_ascii=False,separators=(',',':')).encode()).hexdigest()==c['geography']['facilityArrivalRevision']==l['facilityArrivalRevision']
 assert a['baseFacilityResolutionRevision']==f['revision'] and a['markerRole']=='arrival-approach' and a['arrivalPosition']==f['position']==[658,177] and a['campusArtReferencePosition']==[706,131]
 assert a['anchor']=='Lab' and a['sameInstallation'] and a['soleResearchFacility'] and a['siteZeroSeparate'] and not a['campusReferenceIsActivePin'] and a['discoverAfter']=='E07'
 assert a['productionReleaseBlocked'] and not a['approachRoadVerified'] and not a['physicalFootprintVerified'] and not a['worldCoordinatesVerified'] and f['siteZeroPosition']==[432,45]
 assert l['decisionId']==a['decisionId'] and l['allTenApproved'] and not l['productionApproved'] and not l['executableObjectivesApproved']
 assert l['ownerQuote']=='I approve the helix location recommendation, lock it in.\n\nI approve all recommendations, lock it in.'
 assert r['candidateStatus']=='approved_R50' and l['approvedBeatIds']==[x['id'] for x in r['candidateBeats']] and len(l['approvedBeatIds'])==10
 assert all(x['approval']=='approved_R50' and x['approvalDecision']==l['decisionId'] and not x['executableObjective'] for x in r['candidateBeats'])
 assert all(x is None for x in r['heldDetails'].values())
def validate():
 g=read('ashford_geography');c=read('mission_continuity');check(g,c)
 t=read('mission_acceptance_trace')['campaign_storyline_reconciliation_r50'];q=read('requirements');b=read('program_backlog')
 d=next(x for x in q['approved_decisions'] if x['id']==c['mission21PhysicalLockR50']['decisionId'])
 assert d['requirement_ids']==t['requirements'] and len(q['requirements'])==616 and all(x['status']=='blocked' for x in q['requirements'])
 assert next(x for x in read('decision_traceability')['decisions'] if x['id']==d['id'])==d
 for k in t['requirements']:
  x=next(x for x in q['requirements'] if x['id']==k);j=next(x for x in b['tasks'] if x['id']=='ENG-'+k)
  assert x['acceptance']==x['test']['expected']==j['acceptance'] and x['assignment']['action']==j['action'] and x['assignment']['state']==x['test']['state']=='draft'
 graph=read('objectives/campaign')['nodes'];assert len(graph)==97 and next(x for x in graph if x['id']=='M20-O01')['next'] is None and not any(x['id'] in t['approvedBeatIds'] for x in graph)
 assert read('canon_sync_manifest')['gate_status']=='open' and read('source_crosswalk_r38')['revision']=='R50' and read('asset_artifact_trace')['m21R50PhysicalLock']['noNewApprovedAsset']
 for k,v in [('markerRole','footprint'),('arrivalPosition',[706,131]),('campusReferenceIsActivePin',True),('sameInstallation',False),('siteZeroSeparate',False),('discoverAfter','E06'),('approachRoadVerified',True),('productionReleaseBlocked',False)]:
  bad=copy.deepcopy(g);cb=copy.deepcopy(c);a=bad['facilityArrivalR50'];a[k]=v;a['revision']=hashlib.sha256(json.dumps({k:v for k,v in a.items() if k!='revision'},ensure_ascii=False,separators=(',',':')).encode()).hexdigest();cb['geography']['facilityArrivalRevision']=cb['mission21PhysicalLockR50']['facilityArrivalRevision']=a['revision']
  try:check(bad,cb)
  except AssertionError:continue
  raise AssertionError('Unauthorized geography '+k)
 for k,v in [('approval','proposal_pending'),('executableObjective',True)]:
  cb=copy.deepcopy(c);cb['mission21PhysicalReviewR49']['candidateBeats'][0][k]=v
  try:check(g,cb)
  except AssertionError:continue
  raise AssertionError('Unauthorized staging '+k)
 print('R50 owner approval, ten staging directions, one marker, 4 draft contract links, 10 negative controls passed; production gate open.')
if __name__=='__main__':validate()
