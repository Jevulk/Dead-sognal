"""R41 contextual package recovery, not production acceptance."""
import copy,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
NEW=[f'DS-STORY-M14-{i:02}' for i in range(1,5)]
def check(c):
    z=c['mission14RecoveryR41'];e=z['datedEvidence'];m=c['missions'][13]
    assert z['ownerApprovalQuote']=='I like it, lock it in.' and z['contextRetrievalNotFullTranscript']
    assert z['reviewIdsAreNotObjectiveIds'] and z['productionApproved'] is False
    assert [x['id'] for x in z['beats']]==[f'M14-R41-S{i:02}' for i in range(1,6)]
    assert [x['requirement'] for x in z['beats']]==['DS-LATE-M14-01']+NEW
    assert e['reviewIdentity']=='M14-DATED-SURVIVAL' and e['distinctFrom']==['E05','E06'] and e['commitsAfterSafety']
    assert all(e[k] is None for k in ['currentLocation','currentCondition','vossResponsibility','physicalRecordDetails'])
    assert all(z[k] is None for k in ['exactDispatchCoordinates','productionRoute','finalEnemyRoster','detailedD3ThroughD7','finalHudObjectives','finalDialogueApproval'])
    assert z['definitiveAscendedRecognitionBeforeM16'] is False
    assert m['year']==2044 and m['season']=='fall' and m['homeReturnAfter']
    assert 'Mercer residence start; travel to Refuge' in m['recoveredApprovalEvidence']['approved']
    assert m['recoveredApprovalEvidence']['approvalBoundaryR39']['supersededBy'] and c['evidenceProvenanceR40']['M14']['supersededBy']
    assert z['recoveredDialoguePackageWording']==["You're alive.","I'm coming. I promise."]
    return z
def validate(root=ROOT):
    read=lambda p:json.loads((root/p).read_text());c=read('mission_continuity.json');z=check(c)
    rows={x['id']:x for x in read('requirements.json')['requirements']};jobs={x['id']:x for x in read('program_backlog.json')['tasks']};q={x['id']:x for x in read('semantic_review_queue.json')['items']}
    assert len(rows)==len(q)==616 and all(x['status']=='blocked' for x in rows.values())
    trace=read('mission_acceptance_trace.json')
    assert trace['campaign_storyline_reconciliation_r41']['requirements']==NEW
    t=next(x for x in trace['missions'] if x['mission']==14)
    master=(root/'MASTER_DESIGN_V4_SUPPLEMENT.md').read_text()
    for k in NEW+['DS-LATE-M14-01']:
        a=rows[k];j=jobs['ENG-'+k]
        assert a['source_clause'] in master and a['status']==j['status']=='blocked'
        assert a['assignment']['state']==a['test']['state']=='draft' and not a['evidence']
        assert a['acceptance']==j['acceptance']==a['test']['expected']
        assert k in t['requirement_ids'] and a['test']['id'] in t['test_ids']
        assert q[k]['engineeringDisposition'] in ('blocked_pending_specification','specified_blocked')
    g=read('objectives/campaign.json');assert len(g['nodes'])==97
    assert not any(x['id'] in [b['id'] for b in z['beats']] for x in g['nodes'])
    assert all(x['mode']=='review_only' and x['runtime']=='not_integrated' for x in g['nodes'] if x['id'] in ['M14-O01','M14-O02','M14-O03'])
    assert next(x for x in g['nodes'] if x['id']=='M20-O01')['next'] is None
    assert read('source_crosswalk_r38.json')['revision'] in ('R41','R42','R43','R44','R45','R46','R47','R48','R49','R50') and read('canon_sync_manifest.json')['gate_status']=='open'
    cases=[('ownerApprovalQuote','invented'),('productionRoute','invented'),('detailedD3ThroughD7','invented'),('definitiveAscendedRecognitionBeforeM16',True),('finalDialogueApproval','invented')]
    for k,v in cases:
        n=copy.deepcopy(c);n['mission14RecoveryR41'][k]=v
        try:check(n)
        except AssertionError:continue
        raise AssertionError('Negative control accepted: '+k)
    for k,v in [('currentLocation','invented'),('commitsAfterSafety',False),('distinctFrom',['E06'])]:
        n=copy.deepcopy(c);n['mission14RecoveryR41']['datedEvidence'][k]=v
        try:check(n)
        except AssertionError:continue
        raise AssertionError('Negative control accepted: '+k)
    print('R41: five review beats, four new blocked requirements, eight negative controls; no production claim.')
if __name__=='__main__':validate()
