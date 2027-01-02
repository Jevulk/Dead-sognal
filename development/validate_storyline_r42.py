"""Source-scope regression; does not claim runtime or production acceptance."""
import json,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parent
KEYS=['DS-STORY-M20-01','DS-STORY-M20-03','DS-STORY-M20-04','DS-STORY-FINALE-01','DS-STORY-FINALE-02']
def check(c):
    z=c['m20CausalContinuityR42'];a=z['approvalScope'];e=z['evidence'];r=z['reversal'];b=z['protectedDefeats']
    assert a['ownerResponse']=='Proceed' and a['contextualRecoveryNotFullTranscript']
    assert 'E06 stored in vehicle recorder' in a['notApproved'] and 'exact physical sabotage trigger' in a['notApproved']
    assert (e['transport'],e['video'])==('E05','E06')
    assert all(e[k] is None for k in ('physicalRelationship','concealment','recipient','delivery','sourceMedium'))
    assert e['playbackReadinessBeforeBattle'] and e['playbackAfterPermanentFailure'] and e['personnelResolvedBeforeListening'] and not e['secondRepair']
    assert e['display']=='nearby terminal/screen' and e['noCurrentLocationBeforeWall']
    assert r['cause']=='Claire’s earlier unknowing sabotage' and r['motive']=='Stop Jack interfering with forced medical procedures'
    assert r['sameIdentifiableAlreadyHostileUnit'] and r['permanentOnReturnAndReload'] and r['noRepairRecruitReactivate'] and r['laterMatchingEvidence']
    assert r['exactEarlierSabotageAction'] is None and r['technicalTrigger'] is None and r['jackKnowsCauseAtPlayback'] is False and r['forceLowHealthOrFailure'] is False
    assert b['exceptions']==['M20 Against All Odds designated machines','Site Zero final defense designated final attackers']
    assert all(b[k] is True for k in ('ordinaryOppositionPlayerDefeatable','playerCanDamageOrHinderProtected','preserveVisibleDamageAndRequiredParts','dominionPlayerEarnsDefeat','finiteRefugeForce','wavesOnlyFinalDefense'))
    assert b['falseKillOrDamageReset'] is False and b['requiredLowHealthDeliberateFailureWastedAmmoOrDeath'] is False and b['finalWaveCount'] is None
    assert not z['productionApproved']
    return z
def validate(root=ROOT):
    read=lambda p:json.loads((root/p).read_text())
    c=read('mission_continuity.json');z=check(c);r=read('requirements.json');rows={x['id']:x for x in r['requirements']};jobs={x['id']:x for x in read('program_backlog.json')['tasks']};q={x['id']:x for x in read('semantic_review_queue.json')['items']}
    assert len(rows)==len(q)==616
    trace=read('mission_acceptance_trace.json')
    assert trace['campaign_storyline_reconciliation_r42']['correctedRequirements']==KEYS
    assert all('clarificationR42' in trace[k] for k in ['campaign_m20_identification_r31','campaign_m20_recovery_r32','campaign_m20_encounter_r33'])
    master=(root/'MASTER_DESIGN_V4_SUPPLEMENT.md').read_text()
    for k in KEYS:
        a=rows[k];j=jobs['ENG-'+k]
        assert a['source_clause'] in master and a['status']==j['status']=='blocked'
        assert a['assignment']['state']==a['test']['state']=='draft' and not a['evidence']
        assert a['acceptance']==a['test']['expected']==j['acceptance']
        assert 'R42' in a['reconciliation_note_r42'] and q[k]['engineeringDisposition']=='blocked_pending_specification'
    assert 'reject E06 physical storage' in rows[KEYS[0]]['acceptance']
    assert 'without false kill or damage reset' in rows[KEYS[1]]['acceptance'] and 'on return and reload' in rows[KEYS[1]]['acceptance']
    assert 'hostile personnel are resolved' in rows[KEYS[2]]['acceptance']
    assert 'Dominion defeat must be earned by the player' in rows[KEYS[3]]['acceptance']
    assert 'Only M20 and final Site Zero defense' in rows[KEYS[4]]['acceptance']
    assert 'transport-record inspection only; no Claire footage or delivery path is implied' in (root/'objectives/m20-recovery.js').read_text()
    assert 'not establish' in (root/'M20_ENCOUNTER_R33.md').read_text() and 'rehearsal choices only' in (root/'M20_ENCOUNTER_R33.md').read_text()
    g=read('objectives/campaign.json')
    assert len(g['nodes'])==97 and next(x for x in g['nodes'] if x['id']=='M20-O01')['next'] is None
    assert read('source_crosswalk_r38.json')['revision'] in ('R42','R43','R44','R45','R46','R47','R48','R49','R50') and read('canon_sync_manifest.json')['gate_status']=='open'
    trials=[('evidence','sourceMedium','recorder'),('evidence','recipient','helper'),('evidence','concealment','invented'),('evidence','secondRepair',True),('evidence','personnelResolvedBeforeListening',False),('reversal','technicalTrigger','fixture threshold'),('reversal','motive','Retrieve recording'),('reversal','sameIdentifiableAlreadyHostileUnit',False),('reversal','permanentOnReturnAndReload',False),('reversal','jackKnowsCauseAtPlayback',True),('protectedDefeats','exceptions',['M20 Against All Odds designated machines','Site Zero final defense designated final attackers','Dominion']),('protectedDefeats','falseKillOrDamageReset',True),('protectedDefeats','dominionPlayerEarnsDefeat',False),('protectedDefeats','requiredLowHealthDeliberateFailureWastedAmmoOrDeath',True)]
    for group,key,value in trials:
        n=copy.deepcopy(c);n['m20CausalContinuityR42'][group][key]=value
        try:check(n)
        except AssertionError:continue
        raise AssertionError('Negative control accepted: '+group+'.'+key)
    print('R42: five corrected draft acceptance contracts and 14 negative controls; 616 blocked, no production claim.')
if __name__=='__main__':validate()
