"""R46 design reconciliation, not production acceptance."""
import hashlib,json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
def read(n):return json.loads((P/(n+'.json')).read_text())
def sha(o):return hashlib.sha256(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def check(g,c):
 f=g['facilityResolution'];a=g['atlas'];r=c['m20HelixResolutionR46']
 assert f['revision']==sha({k:v for k,v in f.items() if k!='revision'})==c['geography']['facilityResolutionRevision']==r['facilityResolutionRevision']
 assert a['geographyRevision']==f['legacyGeometryRevision']==sha({k:a[k] for k in ('pins','roadWaypoints','sceneRoutes','assetHashes','canvas')})
 assert (f['name'],f['anchor'],f['retiredAnchor'],f['siteZeroAnchor'])==('Helix','Lab','Helix','Zero') and f['soleResearchFacility']
 assert f['position']==a['pins']['Lab'][:2]==g['coordinates']['Helix']==g['coordinates']['Helix Campus']==[658,177]
 assert f['siteZeroPosition']==a['pins']['Zero'][:2]==[432,45] and f['retiredPosition']==a['pins']['Helix'][:2]==[706,131]
 assert a['aliases']['Helix']==a['aliases']['Helix Campus']=='Lab' and a['aliases']['Site Zero']=='Zero'
 assert not f['approachRoadVerified'] and not f['worldCoordinatesVerified'] and f['productionReleaseBlocked'] and f['discoverAfter']=='E07'
 assert not any(k in a['roadWaypoints'] for k in ('Ash Lab','Lab Ash'))
 assert [v['mission'] for v in r['approvedBeats']]==[14,16,17,18,19,20,21]
 assert all(not v['newMandatoryTravel'] and v['exactPhysicalRecord'] is None for v in r['approvedBeats'])
 assert not r['productionApproved'] and r['reviewIdsAreNotObjectiveIds'] and all(r[k] is None for k in ('exactMark','exactFreightRecord','exactUtilityRecord'))
 assert c['missions'][13]['homeReturnAfter'] and c['missions'][17]['homeReturnAfter']
 assert 'Immediate return to Refuge after M19' in c['transitionPolicy']['m19ToM20']['scope']
 e=next(x for x in c['storylineReconciliationR37']['evidence'] if x['id']=='E07');assert e['canonicalFacility']=='Helix' and e['approvedAtlasAnchor']=='Lab' and e['approvedAtlasPosition']==f['position'] and e['exactFacilityCoordinates'] is None
 return r
def validate():
 g=read('ashford_geography');c=read('mission_continuity');z=check(g,c)
 t=read('mission_acceptance_trace')['campaign_storyline_reconciliation_r46'];r=read('requirements');rows={x['id']:x for x in r['requirements']};jobs={x['id']:x for x in read('program_backlog')['tasks']};master=(P/'MASTER_DESIGN_V4_SUPPLEMENT.md').read_text()
 assert len(rows)==616 and all(x['status']=='blocked' for x in rows.values())
 for k in t['requirements']:
  a=rows[k];j=jobs['ENG-'+k];assert a['source_clause']==a['behavior']==a['assignment']['action']==j['action'] and a['source_clause'] in master and a['acceptance']==a['test']['expected']==j['acceptance']
 assert next(x for x in r['approved_decisions'] if x['id']==z['decisionId'])['requirement_ids']==t['requirements']
 graph=read('objectives/campaign')['nodes'];assert len(graph)==97 and next(x for x in graph if x['id']=='M20-O01')['next'] is None and not any(x['id'] in t['reviewIds'] for x in graph)
 assert read('asset_artifact_trace')['m20R46HelixEvidence']['noNewApprovedAsset']
 assert read('source_crosswalk_r38')['revision'] in ('R46','R47','R48','R49','R50')
 for k,v in [('name','Lab'),('anchor','Helix'),('siteZeroAnchor','Lab'),('soleResearchFacility',False),('discoverAfter','E06'),('productionReleaseBlocked',False)]:
  bad=copy.deepcopy(g);bad['facilityResolution'][k]=v
  try:check(bad,c)
  except AssertionError:continue
  raise AssertionError('Negative control accepted: '+k)
 print('R46: sole Helix, distinct Site Zero, unchanged raw atlas, seven evidence beats, draft contracts and disclosure gate verified.')
if __name__=='__main__':validate()
