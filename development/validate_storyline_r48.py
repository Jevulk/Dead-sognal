"""R48 verifies explicitly approved design scope, not physical staging or production acceptance."""
import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
def read(n):return json.loads((P/(n+'.json')).read_text())
def check(c):
 r=c['mission21RefinementsLockR48']; previous=c['mission21RescueReconciliationR47'];a=r['approvedDirection']
 assert r['ownerQuote']=='I approve, lock it in.' and not r['productionApproved'] and not r['geographyChanged'] and r['reviewIdsAreNotObjectiveIds']
 assert [x['id'] for x in a]==['R47-P01','R47-P02','R47-P03']
 assert all(x['status']=='approved_R48' and x['approvalDecision']==r['decisionId'] and x['historicalStatus']=='proposed_pending' for x in previous['recommendations'])
 assert all(v is None for v in r['heldDetails'].values())
 assert 'restrains Voss alive' in a[0]['scope'] and 'established Refuge support network' in a[0]['scope'] and 'No family escort detour' in a[0]['scope'] and a[0]['custodian'] is None and a[0]['exactHandoffLocation'] is None
 assert 'After the uninterrupted reunion' in a[1]['scope'] and 'patient-protection safeguard' in a[1]['scope'] and 'unintended consequence' in a[1]['scope'] and 'E05 medical transport evidence distinct from E06' in a[1]['scope'] and a[1]['exactEvidence'] is None and a[1]['finalDialogue'] is None
 assert 'Jack and Emma share the ridge observation with Claire joining the same view' in a[2]['scope'] and 'One shared identifying reveal' in a[2]['scope'] and 'player earns' in a[2]['scope'] and a[2]['exactRidgePosition'] is None
 for x in a:
  assert all(v is None for k,v in x.items() if k not in ('id','topic','scope'))
 assert r['priorMobileVerification']['conclusion']=='success' and r['priorMobileVerification']['runId']==53270613772
 assert 'Post-reunion' in c['m20CausalContinuityR43']['explanationTimingR48']
 prepare=next(x for x in c['storylineReconciliationR37']['continuation'] if x['id']=='prepare');assert 'Jack, Emma and Claire' in prepare['outcome']
 return r
def validate():
 c=read('mission_continuity');r=check(c);t=read('mission_acceptance_trace')['campaign_storyline_reconciliation_r48'];req=read('requirements');rows={x['id']:x for x in req['requirements']};jobs={x['id']:x for x in read('program_backlog')['tasks']};master=(P/'MASTER_DESIGN_V4_SUPPLEMENT.md').read_text()
 assert len(rows)==616 and all(x['status']=='blocked' for x in rows.values())
 for k in t['requirements']:
  a=rows[k];j=jobs['ENG-'+k];assert a['source_clause']==a['behavior']==a['assignment']['action']==j['action'] and a['source_clause'] in master and a['acceptance']==a['test']['expected']==j['acceptance'] and a['test']['state']==a['assignment']['state']=='draft' and not a['evidence']
 assert next(x for x in req['approved_decisions'] if x['id']==r['decisionId'])['requirement_ids']==t['requirements']
 assert t['approvedProposalIds']==[x['id'] for x in r['approvedDirection']]
 g=read('ashford_geography');assert g['facilityResolution']['name']=='Helix' and g['facilityResolution']['siteZeroAnchor']=='Zero' and g['facilityResolution']['productionReleaseBlocked']
 graph=read('objectives/campaign')['nodes'];assert len(graph)==97 and next(x for x in graph if x['id']=='M20-O01')['next'] is None and not any(x['id'] in t['approvedProposalIds'] for x in graph)
 assert read('asset_artifact_trace')['m21R48Refinements']['noNewApprovedAsset'] and read('source_crosswalk_r38')['revision'] in ('R48','R49','R50') and read('canon_sync_manifest')['gate_status']=='open'
 tests=[(0,'custodian','invented'),(0,'scope','Voss escapes'),(1,'exactEvidence','invented'),(1,'scope','Claire planned rescue; E05 is E06'),(2,'exactRidgePosition',[1,2]),(2,'scope','Reveal Dominion at Helix')]
 for i,k,v in tests:
  bad=copy.deepcopy(c);bad['mission21RefinementsLockR48']['approvedDirection'][i][k]=v
  try:check(bad)
  except AssertionError:continue
  raise AssertionError('Unauthorized change accepted '+str((i,k)))
 for k,v in [('ownerQuote','invented'),('productionApproved',True),('geographyChanged',True)]:
  bad=copy.deepcopy(c);bad['mission21RefinementsLockR48'][k]=v
  try:check(bad)
  except AssertionError:continue
  raise AssertionError('Unauthorized change accepted '+k)
 print('R48: three explicit owner approvals, four synchronized draft requirements, nine negative controls, original geography/graph protected, production pending.')
if __name__=='__main__':validate()
