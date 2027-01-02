"""R45 verifies provenance/approval boundaries without promoting candidate geography."""
import copy,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
KEYS=['DS-STORY-M20-05','DS-STORY-M21-01']
def check(c):
    w=c['m20EvidenceDeductionR44']; z=c['m20EvidenceProvenanceR45']; b=z['knownBoundaries'];loc=z['locationReview']
    assert 'Lock it in and proceed' in w['ownerReaffirmation'] and z['ownerApproval']['quote']=='Lock it in and proceed'
    assert z['ownerApproval']['scope']=='R44 existing outcome, not R45 recommendations' and z['candidateReviewIdsAreNotObjectiveIds']
    assert [v['mission'] for v in z['candidates']]==[14,16,17,18,19,20]
    assert all(v['approval']=='proposal_pending' and not v['newMandatoryTravel'] and v['exactRecord'] is None for v in z['candidates'] if v['mission']!=19)
    assert z['candidates'][4]['approval']=='existing_guard_not_new_proposal' and not z['candidates'][4]['newMandatoryTravel']
    assert 'former transportation dispatch facility' in z['candidates'][0]['recommendation'] and 'existing home return' in z['candidates'][0]['recommendation']
    assert 'before M19 departure' in z['candidates'][3]['recommendation'] and 'post-M19 trip' in z['candidates'][3]['recommendation']
    assert all(b[k] is None for k in ('exactFreightAcquisition','exactUtilityAcquisition','exactMark')) and not b['productionApproved'] and not b['mandatoryFacilityIndex']
    assert all(b[k] for k in ('m14DatedEvidenceDistinctFromE05E06','m19ImmediateRefuge','noRequiredPostM19HomeStop','noLiveContactBeforeProximity'))
    assert loc['approvedFacilityIdentity'] is None and loc['approvedFacilityCoordinates'] is None and loc['recommendedPlanningAnchor']=='Lab • provisional'
    assert loc['existingAtlasReference']==[658,177] and loc['helixAnchor']==[706,131] and loc['siteZeroAnchor']==[432,45] and loc['legacyRoute']==['Home','Ash','Lab']
    assert loc['explicitOwnerDesignationRequired'] and loc['noRoadWaypointAshLab'] and not loc['approachRoadGeometryVerified'] and loc['releaseOnBothMapsOnlyAfterE07'] and loc['noGeographyChange']
    assert w['discovery']['facilityIdentity'] is None and not w['discovery']['planningAnchorIsProductionFacility']
    assert c['missions'][13]['homeReturnAfter'] and c['missions'][17]['homeReturnAfter']
    assert 'Immediate return to Refuge after M19' in c['transitionPolicy']['m19ToM20']['scope']
    return z
def validate(root=ROOT):
    read=lambda n:json.loads((root/n).read_text());c=read('mission_continuity.json');z=check(c);loc=z['locationReview']
    g=read('ashford_geography.json');assert g['atlas']['pins']['Lab'][:2]==loc['existingAtlasReference'] and 'provisional' in g['atlas']['pins']['Lab'][3]
    assert g['atlas']['pins']['Helix'][:2]==loc['helixAnchor'] and g['atlas']['pins']['Zero'][:2]==loc['siteZeroAnchor']
    route=next(x for x in g['atlas']['sceneRoutes'] if x['atlasScene']==19);assert route['pins']==loc['legacyRoute']
    assert not any(k in g['atlas']['roadWaypoints'] for k in ('Ash Lab','Lab Ash'))
    assert any(x['name']=='Voss facility' and 'unresolved' in x['status'] for x in g['unresolved'])
    d=next(x for x in read('decision_traceability.json')['decisions'] if x['id']==z['ownerApproval']['decisionId']);assert d['requirement_ids']==KEYS and d['implementation']=='unverified'
    r=read('requirements.json');assert next(x for x in r['approved_decisions'] if x['id']==d['id'])['requirement_ids']==KEYS and len(r['requirements'])==616 and all(x['status']=='blocked' for x in r['requirements'])
    t=read('mission_acceptance_trace.json')['campaign_storyline_reconciliation_r45'];assert t['requirements']==KEYS and t['reviewIds']==[x['id'] for x in z['candidates']]
    graph=read('objectives/campaign.json');assert len(graph['nodes'])==97 and next(v for v in graph['nodes'] if v['id']=='M20-O01')['next'] is None and not any(v['id'] in t['reviewIds'] for v in graph['nodes'])
    assert read('asset_artifact_trace.json')['m20R45EvidenceProvenance']['noNewApprovedAsset']
    assert read('source_crosswalk_r38.json')['revision'] in ('R45','R46','R47','R48','R49','R50') and read('canon_sync_manifest.json')['gate_status']=='open'
    trials=[('knownBoundaries','exactFreightAcquisition','invented'),('knownBoundaries','exactUtilityAcquisition','invented'),('knownBoundaries','exactMark','invented'),('knownBoundaries','mandatoryFacilityIndex',True),('knownBoundaries','noRequiredPostM19HomeStop',False),('knownBoundaries','m19ImmediateRefuge',False),('knownBoundaries','productionApproved',True),('locationReview','approvedFacilityIdentity','Lab'),('locationReview','approvedFacilityCoordinates',[658,177]),('locationReview','approachRoadGeometryVerified',True),('locationReview','explicitOwnerDesignationRequired',False),('locationReview','releaseOnBothMapsOnlyAfterE07',False),('ownerApproval','scope','all R45 proposals')]
    for group,key,value in trials:
        bad=copy.deepcopy(c);bad['m20EvidenceProvenanceR45'][group][key]=value
        try:check(bad)
        except AssertionError:continue
        raise AssertionError('Negative control accepted '+group+'.'+key)
    bad=copy.deepcopy(c);bad['m20EvidenceProvenanceR45']['candidates'][0]['approval']='approved'
    try:check(bad)
    except AssertionError:pass
    else:raise AssertionError('Candidate status promoted')
    print('R45: R44 reaffirmed, six reviewed candidate anchors, 14 negative controls, geography unchanged; owner decision and production pending.')
if __name__=='__main__':validate()
