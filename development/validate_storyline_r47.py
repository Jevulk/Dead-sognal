"""R47 source-backed rescue continuity and mobile test alignment; not campaign acceptance."""
import csv, copy, json
from pathlib import Path
P=Path(__file__).resolve().parent
def read(n):return json.loads((P/(n+'.json')).read_text())
def check(c):
 r=c['mission21RescueReconciliationR47']; b=r['beats']; a=r['ownerReaffirmation']
 assert a['quote']=='Lock it in and Proceed' and 'not approval of new R47 staging' in a['scope']
 assert c['m20HelixResolutionR46']['ownerReaffirmationR47']==a
 assert r['reviewIdsAreNotObjectiveIds'] and not r['productionApproved'] and all(x is None for x in r['heldDetails'].values())
 assert [x['id'] for x in b]==[f'R47-S{i:02}' for i in range(1,9)]
 assert 'E07 validated'==b[0]['precondition'] and 'Helix' in b[0]['success']
 assert 'physical proximity' in b[1]['precondition'] and 'damaged local radio' in b[1]['success']
 assert 'finite' in b[2]['success'] and 'neutral patients' in b[2]['success']
 assert 'takes Voss alive' in b[3]['success'] and 'no execution' in b[3]['success']
 assert 'Voss restrained alive' in b[4]['precondition'] and 'uninterrupted' in b[4]['success'] and 'adult' in b[4]['success']
 assert 'unfinished ORIGIN out' in b[5]['success'] and 'not a second lab/research facility' in b[5]['guard'] and 'no Dominion name' in b[5]['guard']
 assert 'first quiet resource' in b[6]['success'] and 'then reconnaissance' in b[6]['success']
 assert 'Jack and Emma' in b[7]['success'] and 'Claire also sees guard for first time' in b[7]['success'] and 'player earns' in b[7]['success']
 assert 'Inside only' in b[7]['success'] and 'no reveal of secret work before entry' in b[7]['guard']
 assert [x['id'] for x in r['recommendations']]==['R47-P01','R47-P02','R47-P03'] and all(x['status']==('approved_R48' if 'mission21RefinementsLockR48' in c else 'proposed_pending') for x in r['recommendations'])
 assert r['testCorrection']['failureRun']==53269286892 and not r['testCorrection']['productionAcceptance']
 return r
def validate():
 c=read('mission_continuity');r=check(c);t=read('mission_acceptance_trace')['campaign_storyline_reconciliation_r47'];q=read('requirements');rows={x['id']:x for x in q['requirements']};jobs={x['id']:x for x in read('program_backlog')['tasks']};master=(P/'MASTER_DESIGN_V4_SUPPLEMENT.md').read_text()
 assert len(rows)==616 and all(x['status']=='blocked' for x in rows.values())
 for k in t['requirements']:
  a=rows[k];j=jobs['ENG-'+k];assert a['source_clause']==a['behavior']==a['assignment']['action']==j['action'] and a['source_clause'] in master and a['acceptance']==a['test']['expected']==j['acceptance']
 assert next(x for x in q['approved_decisions'] if x['id']==r['ownerReaffirmation']['decisionId'])['requirement_ids']==t['requirements']
 assert t['reviewIds']==[x['id'] for x in r['beats']]
 graph=read('objectives/campaign')['nodes'];assert len(graph)==97 and next(x for x in graph if x['id']=='M20-O01')['next'] is None and not any(x['id'] in t['reviewIds'] for x in graph)
 assert read('asset_artifact_trace')['m21R47Rescue']['noNewApprovedAsset']
 assert read('source_crosswalk_r38')['revision'] in ('R47','R48','R49','R50') and read('canon_sync_manifest')['gate_status']=='open'
 with (P/'dialogue_reconciled.csv').open() as f:
  lines=[x for x in csv.DictReader(f) if x['Mission']=='21']
 assert len(lines)==1 and lines[0]['Line']=='I’m so sorry it took me this long.' and 'performance pending' in lines[0]['Approval']
 mobile=(P.parent/'testing/m19-latest.spec.cjs').read_text();assert "toHaveText('Research facility · provisional')" not in mobile and mobile.count("toHaveText('Helix')")==4 and "toEqual(helixPin)" in mobile and "toHaveText('Mercer residence');await page.locator('#branchB').tap()" in mobile
 for k,v in [('vossCustodian','invented'),('radioRange',500),('finaleMissionNumbers',[22,23]),('routeGeometry',[1,2])]:
  bad=copy.deepcopy(c);bad['mission21RescueReconciliationR47']['heldDetails'][k]=v
  try:check(bad)
  except AssertionError:continue
  raise AssertionError('Unverified staging promoted: '+k)
 for i in (0,3,5,7):
  bad=copy.deepcopy(c);bad['mission21RescueReconciliationR47']['beats'][i]['success']='invented'
  try:check(bad)
  except AssertionError:continue
  raise AssertionError('Protected beat changed: '+str(i))
 print('R47: eight source-backed rescue/transition beats, three draft contracts, one recovered dialogue line, eight negative controls, mobile test gate; three proposed staging resolutions and production pending.')
if __name__=='__main__':validate()
