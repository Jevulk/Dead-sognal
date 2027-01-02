"""R39 source-level regression; no promotion to final scene/production approval."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
NEW=['DS-STORY-CAPTIVITY-01','DS-STORY-CAPTIVITY-02','DS-STORY-CAPTIVITY-03','DS-STORY-CAPTIVITY-04','DS-STORY-CAPTIVITY-05','DS-STORY-WINTER-01']
def check_knowledge(c):
    k=next(x for x in c['knowledgeGates']['rules'] if x.get('mission')==20 and x.get('stage')=='post-ambush')
    assert 'Jack does not yet know Claire caused the reversal' in k['knowledge']
    assert 'Claire’s earlier unknowing sabotage causes the reversal' in k['authorOnlyCause']
    assert 'before later explanation' in k['prohibited']
    e=c['storylineReconciliationR37']['evidence'][0]
    assert e['components']['optionalAudio']['scene']=='M07-E03'
    assert e['components']['requiredPaper']['scene']=='M07-E04'
    assert 'independent' in e['components']['requiredPaper']['requirement']
    m=c['missions'][13]['recoveredApprovalEvidence']
    assert ('Mercer residence start; travel to Refuge' in m['approved']) == ('mission14RecoveryR41' in c)
    if 'mission14RecoveryR41' in c: assert m['approvalBoundaryR39']['supersededBy']
    assert m['approvalBoundaryR39']['reportedNotOriginalSceneApproval']
    z=c['captivityToRecoveryReviewR39']
    assert z['reviewIdsAreNotObjectiveIds'] is True
    assert all(z[k] is None for k in ('authoredCutOrder','physicalVideoConcealment','physicalVideoTransfer','productionVideoSource','machineTrigger'))
    assert z['optionalWinterRescue']['mustNotGateMain'] and z['optionalWinterRescue']['distinctFromRequiredM7Eli']
    assert z['optionalWinterRescue']['exactWinterOrPerson'] is None
    assert [x['reviewId'] for x in z['stages']]==[f'C{i:02}' for i in range(1,7)]+[f'J{i:02}' for i in range(1,16)]
    assert all(all(x[k] for k in ['source','knowledgeBoundary','prohibited','requirement','status']) for x in z['stages'])
    assert 'not Claire’s causal role' in z['stages'][10]['knowledgeBoundary']
    return z
def validate(root=ROOT):
    read=lambda p:json.loads((root/p).read_text())
    c=read('mission_continuity.json'); z=check_knowledge(c)
    master=(root/'MASTER_DESIGN_V4_SUPPLEMENT.md').read_text()
    assert 'Ascended machine malfunction saves Jack in near-death encounter' not in master
    assert 'exact Voss encounter outcome requires original scene verification' not in master
    r=read('requirements.json')['requirements']; rows={x['id']:x for x in r}
    jobs={x['id']:x for x in read('program_backlog.json')['tasks']}
    q={x['id']:x for x in read('semantic_review_queue.json')['items']}
    assert len(r)==len(rows)==616 and len(q)==616
    assert sum(x['status']=='blocked' for x in r)==616
    trace=read('mission_acceptance_trace.json')['campaign_storyline_reconciliation_r39']
    assert trace['requirements']==NEW and trace['reviewIds']==[x['reviewId'] for x in z['stages']]
    for key in NEW:
        a=rows[key];j=jobs['ENG-'+key]
        assert a['source_clause']==a['behavior']==j['action']==a['assignment']['action']
        assert a['source_clause'] in master and a['source_reference']
        assert a['acceptance']==a['test']['expected']==j['acceptance']
        assert a['status']==j['status']=='blocked' and a['test']['state']==a['assignment']['state']=='draft'
        assert not a['evidence'] and q[key]['engineeringDisposition']=='blocked_pending_specification'
    assert all(x['requirement'] in rows for x in z['stages'])
    g=read('objectives/campaign.json')
    assert len(g['nodes'])==97 and next(x for x in g['nodes'] if x['id']=='M20-O01')['next'] is None
    assert not any(x['id'] in {s['reviewId'] for s in z['stages']} for x in g['nodes'])
    cross=read('source_crosswalk_r38.json')
    assert cross['revision'] in ('R39','R40','R41','R42','R43','R44','R45','R46','R47','R48','R49','R50') and cross['summary']['inventory']==616
    maya=next(x for x in cross['items'] if x['id']=='DS-CHARACTER-05-006')
    assert 'approximately 36 in 2049' in maya['note'] and 'approximately 42' not in maya['note']
    d={x['id']:x for x in read('decision_traceability.json')['decisions']}
    for i in range(1,6):
        item=d[f'DEC-{i:03}'];assert item['approval_evidence']['recovered_original_story_lock_sections']
        assert item['mission_scene_links'] and set(item['requirement_ids'])<=rows.keys()
        assert item['implementation']=='unverified'
    assert read('canon_sync_manifest.json')['gate_status']=='open'
    # Negative controls: fail closed if key evidence knowledge is prematurely promoted.
    import copy
    bad=copy.deepcopy(c);next(x for x in bad['knowledgeGates']['rules'] if x.get('mission')==20 and x.get('stage')=='post-ambush')['knowledge']='Jack knows Claire sabotaged the machine'
    bad2=copy.deepcopy(c);bad2['captivityToRecoveryReviewR39']['physicalVideoTransfer']='unverified recorder asserted'
    bad3=copy.deepcopy(c);bad3['captivityToRecoveryReviewR39']['optionalWinterRescue']['mustNotGateMain']=False
    for trial in [bad,bad2,bad3]:
        try:check_knowledge(trial)
        except AssertionError:continue
        raise AssertionError('Negative control incorrectly accepted')
    print('R39 source gates: 21 review beats, 6 blocked clauses, 616 source records, three negative controls; no production claim.')
if __name__=='__main__':validate()
