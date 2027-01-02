"""R38: every requirement gets a pinned, inspectable source anchor.
Source mapping is not independent approval authentication, implementation or release.
"""
import hashlib,json,subprocess
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parent
MASTER='MASTER_DESIGN_V4_SUPPLEMENT.md'
def read(root,name):return json.loads((root/name).read_text())
def blob(path):return subprocess.check_output(['git','hash-object',str(path)],text=True).strip()
def digest(text):return hashlib.sha256(text.encode()).hexdigest()
def build(root=ROOT):
    registry=read(root,'requirements.json'); c=read(root,'mission_continuity.json')
    master=(root/MASTER).read_text()
    files={MASTER:master.splitlines()}
    def anchor(file,start,end=None):
        if file not in files:files[file]=(root/file).read_text().splitlines()
        end=start if end is None else end
        assert 1<=start<=end<=len(files[file]),(file,start,end)
        return {'path':file,'start':start,'end':end,'sha256':digest('\n'.join(files[file][start-1:end]))}
    def select(needle,file=MASTER):
        if file not in files:files[file]=(root/file).read_text().splitlines()
        matches=[i for i,l in enumerate(files[file],1) if needle in l]
        assert len(matches)==1,(needle,file,matches)
        return anchor(file,matches[0])
    scenes={s['evidenceId']:(m['id'],s) for m in c['missions'] for s in m.get('objectiveReview',{}).get('sceneCoverage',[]) if 'evidenceId' in s}
    output=[]
    for r in registry['requirements']:
        key=r['id'];clause=r['source_clause'];rec={'id':key,'sourceClauseSha256':digest(clause),'approvalStatus':'Source mapping only; individual approval/production acceptance not promoted'}
        if clause in master:
            p=master.index(clause);start=master[:p].count('\n')+1;end=start+clause.count('\n')
            rec.update(method='literal_master',anchors=[anchor(MASTER,start,end)])
        elif r.get('scene_evidence_id') in scenes and scenes[r['scene_evidence_id']][1].get('sourceAction')==clause:
            n,s=scenes[r['scene_evidence_id']]
            rec.update(method='exact_recovered_scene',mission=n,sceneEvidenceId=s['evidenceId'],anchors=[select('"evidenceId": "'+s['evidenceId']+'"','mission_continuity.json')],originalReference=s['source'],note='Exact sourceAction in recovered mission register; underlying scene approval/implementation remains unverified.')
        elif key.startswith('DS-EMOTION-03A-'):
            a=select('Emotional arc: 2042 fear/search');l=files[MASTER][a['start']-1];assert clause.casefold() in l.casefold(),key
            rec.update(method='case_normalized_master',anchors=[a],note='Same clause with sentence capitalization.')
        elif key.startswith('DS-CHARACTER-05-'):
            a=select('2042 baseline ages: Jack 42');l=files[MASTER][a['start']-1]
            assert '49, 47, 24, 68, 36, 42, 54 and 62' in l and 'subject to birthdays and survival' in l and 'Calculate later ages from actual elapsed time' in l
            index=int(key.rsplit('-',1)[1])-2
            pairs=[('Jack',42,49),('Claire',40,47),('Emma',17,24),('Walter',61,68),('Maya',29,36),('Ethan',35,42),('Rebecca',47,54),('Voss',55,62)]
            name,base,later=pairs[index]
            assert name in clause and f'approximately {later} in 2049' in clause and f'{name} {base}' in l
            rec.update(method='reconciled_master_summary',anchors=[a],note=f'Age-table decomposition: {name} {base} in 2042, approximately {later} in 2049, calculate later ages from actual elapsed time.')
        elif key.startswith('DS-WORLD-16-SEASONAL-'):
            a=select('Use approved mission chronology in mission_continuity.json for M10–M19.')
            b=select('M10 early fall 2042; M11 fall 2042 (supersedes winter reference)')
            l=files[MASTER][a['start']-1]
            assert 'no fixed finale or recovery season is imposed' in l and 'Exact local weather and climate remain subject to geographic review' in l
            rec.update(method='reconciled_master_summary',anchors=[a,b],note='Chronology approved only for M10–M19; later season examples illustrative, not imposed; local climatic values unresolved.')
        elif key.startswith('DS-SETTLEMENT-08-'):
            a=select('Target 18 persistent communities: four major');l=files[MASTER][a['start']-1]
            assert ('Proposed active community counts 2042:2, 2043:5, 2045:9, 2047:14' in l if key.endswith('013') else 'Refuge evolves from emergency depot shelter 2043 to stability 2045, established community 2047, gradual recovery thereafter' in l)
            rec.update(method='reconciled_master_summary',anchors=[a],note='Shared punctuation/summary of existing population and recovery policy; counts remain proposed and capacity-dependent.')
        elif key.startswith(('WP-','CV-','CP-')):
            prefix=key[:2]
            a=select({'WP':'WP-01–06: Reinforcements','CV':'CV-01–10: Jack can observe','CP':'CP-01–06 approved:'}[prefix])
            l=files[MASTER][a['start']-1].casefold()
            normalized=clause.casefold()
            candidates=[normalized,normalized.replace('reinforcements ','',1),normalized.replace(' and ','/'),normalized.replace(' and ','/').replace('secured discoveries/completed','secured discoveries/completed'),normalized.replace('frequency and composition','frequency/composition')]
            assert any(s in l for s in candidates),(key,clause)
            rec.update(method='reconciled_master_summary',anchors=[a],note='Individual rule decomposed from approved compressed enumerated policy; finite forces and committed persistence remain controlling.')
        elif key=='DS-PLAY-01':
            a=select('Main objective remains visible during gameplay, advances automatically and cannot be untracked; hide HUD during cinematics.')
            b=select('R24 owner direction: every main objective must be detailed')
            rec.update(method='reconciled_master_summary',anchors=[a,b],note='Combined original HUD ownership and R24 objective/guidance policy; production campaign runtime remains blocked.')
        elif key=='DS-M19-PUZZLE-02':
            a=select('The Hawthorne Dam communications repair uses nine located metal tokens')
            b=select('The communications terminal must be physically mounted on a solid wall in room D at Jack')
            z=select('Supersedes the freestanding R10 cabinet. Mount flush','m19-physical/README.md')
            rec.update(method='reconciled_master_summary',anchors=[a,b,z],note='R8 token constraint plus owner R11 wall mount; real Jack eye height and production interaction not verified.')
        elif key=='DS-HUMAN-ELI-01':
            a=select('This locks the proposed M7 required encounter and recurring Eli arc','eli-arc/README.md')
            b=select('Persist met, actual safe arrival, completed goodbye','eli-arc/README.md')
            z=select('R23b — owner clarification: Jack must physically approach','eli-arc/README.md')
            rec.update(method='reconciled_master_summary',anchors=[a,b,z],note='Combined Dec 30 explicit exception and R23b approach lock, not optional arc or fabricated history.')
        else:
            raise AssertionError('Unresolved source: '+key)
        output.append(rec)
    counts=Counter(x['method'] for x in output)
    return {'revision':'R44','masterBlob':blob(root/MASTER),'registryBlob':blob(root/'requirements.json'),'scope':'Every current source clause; not historical source approval or gameplay acceptance','summary':{'inventory':len(output),'byMethod':dict(sorted(counts.items())),'unmapped':0,'semanticApprovalGate':'open','productionAcceptanceGate':'open','originalRequirementInventory':598,'additionalStoryAcceptanceRequirements':len(output)-598},'items':output}
def validate(root=ROOT):
    expected=build(root)
    actual=read(root,'source_crosswalk_r38.json')
    assert expected==actual,'Source crosswalk drift; review changed clause and regenerate, never silently promote.'
    assert len({x['id'] for x in actual['items']})==actual['summary']['inventory']
    print(json.dumps(actual['summary'],indent=2))
if __name__=='__main__':
    import sys
    if '--record-reviewed-crosswalk' in sys.argv:
        data=build();(ROOT/'source_crosswalk_r38.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    else:validate()
