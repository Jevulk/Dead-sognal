"""R40 evidence/approval regression; source validation only."""
import copy,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def check(c):
    z=c['evidenceProvenanceR40']; v=z['video']; e={x['id']:x for x in c['storylineReconciliationR37']['evidence']}
    assert (v['narrativeIdentity'],v['distinctFrom'])==('E06','E05')
    assert v['display']=='nearby terminal/screen' and v['automaticAfterDesignatedMachineFailure'] and v['sentBeforeBattle'] and v['noSecondRepair'] and v['accessibleAtLastCover']
    assert all(v[k] is None for k in ('concealment','delivery','sourceMedium','physicalRelationToE05','trigger','locationAtPlayback'))
    if 'm20CausalContinuityR43' in c:
        assert z['supersededForVideoAndSabotageBy'] and e['E05']['physicalRelationToE06']==e['E06']['physicalRelationToTransportRecorder'] and 'independently' in e['E05']['physicalRelationToE06']
    else:
        assert e['E05']['physicalRelationToE06'] is None and e['E06']['physicalRelationToTransportRecorder'] is None
    assert all('proposed' in x['status'] and 'not custody approval' in x['status'] for x in z['proposalSources'])
    a=z['ambush'];assert a['motive']=='Stop Jack interfering with forced medical procedures' and a['knownToJackAtPlayback'] is False and a['attackingUnitPermanentlyFails']
    m=z['M14'];assert m['sceneApproval'] is None and m['productionRoute'] is None and 'Mercer residence start' in m['provisional'] and 'Refuge direction' in m['provisional']
    assert m['fixed']==['fall 2044','post-mission home return','campaign recovery and retention rules']
    officer=z['M13M17'];assert officer['sameOfficerSurvivesM13AndReturnsM17'] and officer['directsPursuit'] and officer['ultimateFate'] is None
    assert c['missions'][13]['homeReturnAfter'] and c['missions'][13]['year']==2044 and c['missions'][13]['season']=='fall'
    assert all(x['status']=='source-corrected, production and exact provenance blocked' for x in [z])
    return z
def validate(root=ROOT):
    read=lambda p:json.loads((root/p).read_text())
    c=read('mission_continuity.json'); z=check(c)
    rows={x['id']:x for x in read('requirements.json')['requirements']}; jobs={x['id']:x for x in read('program_backlog.json')['tasks']}
    trace=read('mission_acceptance_trace.json')['campaign_storyline_reconciliation_r40']
    assert len(rows)==616 and all(x['status']=='blocked' for x in rows.values())
    assert set(trace['correctedRequirements'])=={'DS-LATE-M14-01','DS-LATE-M13-04','DS-STORY-M20-04'}
    for k in trace['correctedRequirements']:
        x=rows[k];j=jobs['ENG-'+k]
        assert x['status']==j['status']=='blocked' and x['assignment']['state']==x['test']['state']=='draft'
        assert x['test']['expected']==j['acceptance']==x['acceptance'] and not x['evidence']
    assert z['M14']['supersededBy'] and 'Mercer residence departure, Refuge first destination' in rows['DS-LATE-M14-01']['source_clause']
    assert 'Reject invented dispatch coordinates' in rows['DS-LATE-M14-01']['acceptance']
    assert 'same relief officer survives M13 and directs pursuit in M17' in rows['DS-LATE-M13-04']['acceptance']
    assert 'nearby terminal/screen' in rows['DS-STORY-M20-04']['acceptance'] and 'without a second repair' in rows['DS-STORY-M20-04']['acceptance']
    g=read('objectives/campaign.json');assert len(g['nodes'])==97
    assert all(x['mode']=='review_only' and x['runtime']=='not_integrated' for x in g['nodes'] if x['id'] in z['M14']['reviewOnlyObjectiveIds'])
    assert next(x for x in g['nodes'] if x['id']=='M20-O01')['next'] is None
    assert read('source_crosswalk_r38.json')['revision'] in ('R41','R42','R43','R44','R45','R46','R47','R48','R49','R50')
    assert read('canon_sync_manifest.json')['gate_status']=='open'
    cases=[('video','delivery','unverified carrier recorder'),('ambush','motive','Recover the recording'),('ambush','knownToJackAtPlayback',True),('M14','sceneApproval','unverified start'),('M13M17','sameOfficerSurvivesM13AndReturnsM17',False)]
    for group,k,val in cases:
        n=copy.deepcopy(c);n['evidenceProvenanceR40'][group][k]=val
        try:check(n)
        except AssertionError:continue
        raise AssertionError('Unverified promotion passed: '+k)
    print('R40: three corrected draft requirements, three corrected scene anchors, five negative controls; 616 blocked; no production claim.')
if __name__=='__main__':validate()
