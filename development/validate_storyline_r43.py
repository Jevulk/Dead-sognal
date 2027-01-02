"""Explicit R43 owner lock: narrative approval and source acceptance, not production."""
import json,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parent
KEYS=['DS-STORY-CAPTIVITY-02','DS-STORY-CAPTIVITY-03','DS-STORY-CAPTIVITY-04','DS-STORY-M20-01','DS-STORY-M20-03','DS-STORY-M20-04']
def check(c):
    z=c['m20CausalContinuityR43'];a=z['ownerApproval'];v=z['video'];s=z['sabotage']
    assert a['quote']=='Lock it in and continue reconciliation' and a['dateLocal']=='2027-01-02' and a['newApprovalNotHistoricalRecovery']
    assert (v['identity'],v['distinctFrom'])==('E06','E05') and v['recordedBy']=='Claire' and v['subjects']==['Claire','Emma']
    assert v['recordedAt']=='Voss research facility' and v['concealedIn']=='routine research archive'
    assert v['separateCopy'] and v['emmaAssists'] and v['helperRole']=='sympathetic Ascended worker' and v['route']=='established supply network to Refuge'
    assert v['deliveryIndependentOfMedicalTransportInvestigation'] and v['medicalTransportRecorderIsSource'] is False
    assert all(v[k] is None for k in ['helperIdentity','intendedAddressee','exactRecordingDevice','exactCopyMedium','exactHandoffLogistics','exactPlaybackHardware','exactRestorationImplementation'])
    assert all(v[k] is True for k in ['sentBeforeBattleDuringEarlierInterference','independentOfDamagedRadioLiveRange','preparedDuringInitialWork','attackInterruptsPreparedPlaybackEquipment','automaticAfterHostileMachinesDisabled','personnelResolvedBeforeListening','datedSurvivalAndLabClueOnly','homeDeductionRequired'])
    assert v['display']=='nearby terminal/screen' and v['secondRepairPromptOrRoomChange'] is False and v['currentFamilyLocationOrConditionKnown'] is False
    assert s['intention']=='Prevent a forced medical procedure' and s['action']=='Restore a patient-protection safeguard'
    assert s['machineConnection']=='Ascended security machine connected to facility systems' and s['effect']=='conflicting instructions'
    assert s['claireKnowsMachineAffected'] is False and s['deliberateRescue'] is False
    assert s['earlierMalfunctionForeshadows'] and s['exactForeshadowPlacement'] is None and s['m20Trigger']=='conflicting commands cause malfunction again'
    assert all(s[k] is True for k in ['sameIdentifiableAlreadyHostileUnit','destroysDesignatedOtherMachines','permanentFailureOnReturnAndReload','laterMatchingEvidenceExplainsCause'])
    assert s['jackKnowsCauseAtPlayback'] is False and s['exactTechnicalImplementation'] is None and s['mandatoryLowHealthFailureOrWastedAmmo'] is False
    assert z['ambushMotive']=='Stop Jack interfering with forced medical procedures' and z['authoredCutOrder'] is None and z['reviewIdsAreNotObjectiveIds'] and not z['productionApproved']
    e={x['id']:x for x in c['storylineReconciliationR37']['evidence']}
    assert e['E05']['physicalRelationToE06']==e['E06']['physicalRelationToTransportRecorder'] and 'independently' in e['E05']['physicalRelationToE06']
    assert e['E06']['concealmentMethod']=='Routine research archive' and 'established supply network' in e['E06']['deliveryPath'] and e['E06']['physicalDeliveryMedium'] is None
    for k in ['captivityToRecoveryReviewR39','evidenceProvenanceR40','m20CausalContinuityR42']:assert 'm20CausalContinuityR43' in c[k]['supersededForVideoAndSabotageBy']
    assert len(z['reviewBeats'])==8 and len({b['reviewId'] for b in z['reviewBeats']})==8
    k=next(x for x in c['knowledgeGates']['rules'] if x.get('mission')==20 and x.get('stage')=='post-ambush')
    assert 'Jack does not yet know Claire caused the reversal' in k['knowledge'] and 'not E05' in k['authorOnlyDelivery']
    return z
def validate(root=ROOT):
    read=lambda n:json.loads((root/n).read_text());c=read('mission_continuity.json');z=check(c);r=read('requirements.json');rows={x['id']:x for x in r['requirements']};jobs={x['id']:x for x in read('program_backlog.json')['tasks']};q={x['id']:x for x in read('semantic_review_queue.json')['items']}
    assert len(rows)==len(q)==616 and all(x['status']=='blocked' for x in rows.values())
    t=read('mission_acceptance_trace.json')['campaign_storyline_reconciliation_r43'];assert t['requirements']==KEYS and t['reviewIds']==[x['reviewId'] for x in z['reviewBeats']]
    m=(root/'MASTER_DESIGN_V4_SUPPLEMENT.md').read_text()
    for key in KEYS:
        a=rows[key];j=jobs['ENG-'+key]
        assert a['source_clause']==a['behavior']==a['assignment']['action']==j['action'] and a['source_clause'] in m
        assert a['acceptance']==a['test']['expected']==j['acceptance']
        assert a['test']['state']==a['assignment']['state']=='draft' and a['status']==j['status']=='blocked' and not a['evidence']
        assert q[key]['engineeringDisposition']=='blocked_pending_specification' and 'R43' in a['reconciliation_note_r43']
    d=next(x for x in read('decision_traceability.json')['decisions'] if x['id']=='DEC-M20-CAUSAL-LOCK-20270102-R43')
    assert d['requirement_ids']==KEYS and d['mission_scene_links']==t['reviewIds'] and d['implementation']=='unverified'
    assert next(x for x in r['approved_decisions'] if x['id']==d['id'])['requirement_ids']==KEYS
    art=read('asset_artifact_trace.json')['m20R43NarrativeAssets'];assert art['noNewApprovedAsset'] and art['requirements']==KEYS
    g=read('objectives/campaign.json');assert len(g['nodes'])==97 and next(x for x in g['nodes'] if x['id']=='M20-O01')['next'] is None
    assert not any(x['id'] in t['reviewIds'] for x in g['nodes'])
    assert read('source_crosswalk_r38.json')['revision'] in ('R43','R44','R45','R46','R47','R48','R49','R50') and read('canon_sync_manifest.json')['gate_status']=='open'
    trials=[('video','concealedIn','transport recorder'),('video','medicalTransportRecorderIsSource',True),('video','emmaAssists',False),('video','route','invented route'),('video','exactCopyMedium','invented device'),('video','helperIdentity','invented name'),('video','attackInterruptsPreparedPlaybackEquipment',False),('video','secondRepairPromptOrRoomChange',True),('video','currentFamilyLocationOrConditionKnown',True),('video','homeDeductionRequired',False),('sabotage','action','program Jack rescue'),('sabotage','claireKnowsMachineAffected',True),('sabotage','earlierMalfunctionForeshadows',False),('sabotage','m20Trigger','health threshold'),('sabotage','sameIdentifiableAlreadyHostileUnit',False),('sabotage','jackKnowsCauseAtPlayback',True),('sabotage','permanentFailureOnReturnAndReload',False),('sabotage','mandatoryLowHealthFailureOrWastedAmmo',True)]
    for group,key,value in trials:
        n=copy.deepcopy(c);n['m20CausalContinuityR43'][group][key]=value
        try:check(n)
        except AssertionError:continue
        raise AssertionError('Negative control accepted: '+group+'.'+key)
    print('R43: 8 approved-direction review beats, 6 synchronized blocked contracts, 18 negative controls; production unverified.')
if __name__=='__main__':validate()
