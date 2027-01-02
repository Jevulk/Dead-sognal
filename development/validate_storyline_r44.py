"""R44 verifies recovery and trace consistency, not production gameplay."""
import copy, json, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
KEYS=['DS-STORY-M20-05','DS-STORY-M21-01']
def check(c):
    x=c['m20EvidenceDeductionR44']; i=x['inputs']; a=x['interaction']; g=x['discovery']; h=x['handoff']
    assert x['reviewIdsAreNotObjectiveIds'] and not x['productionApproved']
    assert i['newEvidence']=='E06 recorded laboratory marking'
    assert i['freightOriginal']=='large freight diagram already at Mercer residence' and i['utilityOriginal']=='large utility survey already at Mercer residence'
    assert not i['journalHasNecessarySpatialDetail'] and i['priorEstablishmentRequired'] and i['credibleAlternateClueAccess'] and not i['newMandatoryCollectible']
    assert all(i[k] is None for k in ('exactPriorAcquisitionScenes','exactPhysicalLaboratoryMarking','exactFreightDocument','exactUtilityDocument'))
    assert a['location']=='M01-I04 kitchen-facing mudroom partition'
    assert all(a[k] for k in ('wornPhotos','pinsOrTacksOnly','physicalJigsaw','supportedDetachRotateReinsert','tracePinnedPaper','accessibleDifficulty','savePlacement','reinspection'))
    assert not a['connectingObjects'] and not a['incompleteContactCommits'] and a['otherFinalDialogue'] is None
    assert a['wrongChoiceSelfTalk']=='No, I don’t think that’s right.'
    assert g['uniqueMatchRequired'] and g['facilityIdentity'] is None and g['facilityCoordinates'] is None and g['helixCampusIsProductionFacility'] is None
    assert g['planningAnchor']=='Lab • provisional' and not g['planningAnchorIsProductionFacility'] and not g['prematureMarker']
    assert all(g[k] for k in ('sameGeographyBothMaps','productionMarkerReleaseBlocked','noAtlasArtOrCoordinateChange'))
    assert all(h[k] for k in ('atomicE07DiscoveryAndM21Objective','immediate','sameObjectiveAfterReload','cinematicSkipPreservesClue'))
    assert not any(h[k] for k in ('requiredErrand','sleepOrTimeJump','liveContactBeforeProximity','currentFamilyConditionConfirmed'))
    beats=x['reviewBeats'];assert [b['reviewId'] for b in beats]==[f'R44-W0{i}' for i in range(1,7)]
    assert [b['workingObjective'] for b in beats]==['Return to the Mercer residence','Inspect the evidence wall','Match the laboratory marking','Align the freight route and utility survey','Trace the matching service branch','Begin Mission 21 — Bring Them Home']
    assert 'Breaker clears exit and Responder assists' in beats[0]['precondition'] and 'sole matching installation' in beats[4]['success']
    assert 'Entire E07 deduction succeeds' in beats[5]['precondition']
    e=next(z for z in c['storylineReconciliationR37']['evidence'] if z['id']=='E07');assert all(e[k] is None for k in ('exactOriginalAcquisitionScenes','exactFacilityIdentity','exactFacilityCoordinates')) and 'sole matching installation' in e['acquisition']
    return x
def validate(root=ROOT):
    read=lambda n:json.loads((root/n).read_text());c=read('mission_continuity.json');x=check(c)
    r=read('requirements.json');rows={a['id']:a for a in r['requirements']};jobs={a['id']:a for a in read('program_backlog.json')['tasks']};q={a['id']:a for a in read('semantic_review_queue.json')['items']}
    master=(root/'MASTER_DESIGN_V4_SUPPLEMENT.md').read_text()
    assert len(rows)==len(q)==616 and all(a['status']=='blocked' for a in rows.values())
    for k in KEYS:
        a=rows[k];j=jobs['ENG-'+k];assert a['source_clause']==a['behavior']==a['assignment']['action']==j['action'] and a['source_clause'] in master
        assert a['acceptance']==a['test']['expected']==j['acceptance'] and a['status']==j['status']=='blocked' and a['test']['state']==a['assignment']['state']=='draft' and not a['evidence']
        assert q[k]['engineeringDisposition']=='blocked_pending_specification' and 'R44' in a['reconciliation_note_r44']
    a=read('mission_acceptance_trace.json')['campaign_storyline_reconciliation_r44'];assert a['requirements']==KEYS and a['reviewIds']==[b['reviewId'] for b in x['reviewBeats']]
    assert read('asset_artifact_trace.json')['m20R44EvidenceWall']['noNewApprovedAsset']
    geo=read('ashford_geography.json');assert 'Lab • provisional' in geo['atlas']['pins']['Lab'] and any(a['name']=='Voss facility' and 'unresolved' in a['status'] for a in geo['unresolved'])
    g=read('objectives/campaign.json');assert len(g['nodes'])==97 and next(z for z in g['nodes'] if z['id']=='M20-O01')['next'] is None and not any(z['id'] in a['reviewIds'] for z in g['nodes'])
    assert 'fixtureOnly:true' in (root/'objectives/m20-wall.js').read_text()
    assert read('canon_sync_manifest.json')['gate_status']=='open' and read('source_crosswalk_r38.json')['revision'] in ('R44','R45','R46','R47','R48','R49','R50')
    trials=[('inputs','journalHasNecessarySpatialDetail',True),('inputs','priorEstablishmentRequired',False),('inputs','newMandatoryCollectible',True),('inputs','credibleAlternateClueAccess',False),('inputs','exactFreightDocument','invented'),('interaction','pinsOrTacksOnly',False),('interaction','connectingObjects',True),('interaction','physicalJigsaw',False),('interaction','savePlacement',False),('interaction','incompleteContactCommits',True),('discovery','uniqueMatchRequired',False),('discovery','planningAnchorIsProductionFacility',True),('discovery','facilityCoordinates',[1,2]),('discovery','sameGeographyBothMaps',False),('discovery','prematureMarker',True),('discovery','productionMarkerReleaseBlocked',False),('handoff','atomicE07DiscoveryAndM21Objective',False),('handoff','immediate',False),('handoff','sleepOrTimeJump',True),('handoff','liveContactBeforeProximity',True),('handoff','requiredErrand',True),('handoff','sameObjectiveAfterReload',False)]
    for group,key,value in trials:
        bad=copy.deepcopy(c);bad['m20EvidenceDeductionR44'][group][key]=value
        try:check(bad)
        except AssertionError:continue
        raise AssertionError('Negative control accepted: '+group+'.'+key)
    bad=copy.deepcopy(c);bad['m20EvidenceDeductionR44']['reviewBeats'][2:4]=reversed(bad['m20EvidenceDeductionR44']['reviewBeats'][2:4])
    try:check(bad)
    except AssertionError:pass
    else:raise AssertionError('Reordered evidence match and alignment accepted')
    print('R44: 6 source-backed review beats, 2 reconciled draft contracts, 23 negative controls; production unverified.')
if __name__=='__main__':validate()
