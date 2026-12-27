"""Evidence and trace validation only; historical source recovery is not approval."""
def validate_scene_recovery(registry, baseline, tasks, trace, continuity, dialogue, semantic_queue):
    errors=[]
    recovered=trace.get('scene_recovery_batch_10',{})
    rows={x['id']:x for x in registry}
    jobs={x['id']:x for x in tasks}
    queue={x['id']:x for x in semantic_queue['items']}
    known=set(rows)|{x['id'] for x in baseline}
    records={m['id']:m for m in continuity['missions']}
    mission_trace={m['mission']:m for m in trace['missions']}
    refs={int(x['index']):x for x in dialogue}
    expected={'DS-SCENE-'+e['evidenceId']:(mid,e)
              for mid in range(3,11) for e in records[mid]['objectiveReview']['sceneCoverage']}
    ids=recovered.get('requirements',[])
    if len(ids)!=len(set(ids)) or set(ids)!=set(expected) or {k for k in rows if k.startswith('DS-SCENE-')}!=set(expected):
        errors.append('Scene recovery corpus coverage mismatch')
    if {k for k in jobs if k.startswith('ENG-DS-SCENE-')}!={'ENG-'+k for k in expected}:
        errors.append('Scene recovery assignment coverage mismatch')
    for key,(mid,e) in expected.items():
        row=rows.get(key,{})
        spec=row.get('engineering_review',{})
        job=jobs.get('ENG-'+key,{})
        assignment=row.get('assignment',{})
        test=row.get('test',{})
        trace_ids=mission_trace.get(mid,{}).get('requirement_ids',[])
        if (row.get('mission')!=mid or row.get('scene_evidence_id')!=e['evidenceId']
            or row.get('source_clause')!=e['sourceAction'] or row.get('source_reference')!=e['source']
            or row.get('source_approval_status')!=e['approvalStatus']
            or spec.get('objective_text')!=e.get('objectiveText')
            or spec.get('source_outcome')!=e.get('sourceOutcome')
            or spec.get('source_boundary_status')!=e['boundaryStatus']
            or spec.get('dialogue_rows')!=e.get('dialogueRows',[])):
            errors.append('Scene source drift '+key)
        if any(i not in refs or int(refs[i]['Mission'])!=mid for i in spec.get('dialogue_rows',[])):
            errors.append('Cross-mission dialogue reference '+key)
        if not all(spec.get(f) for f in ('given','when','then','negative_control','remaining')) or not row.get('blocker') or not row.get('parents') or not set(row['parents'])<=known:
            errors.append('Incomplete scene review '+key)
        if (key not in trace_ids or sum(key in m.get('requirement_ids',[]) for m in trace['missions'])!=1
            or assignment.get('id')!='ENG-'+key or job.get('requirement')!=key
            or job.get('test_id')!=test.get('id') or test.get('id')!='TEST-'+key
            or row.get('acceptance')!=test.get('expected') or row.get('acceptance')!=job.get('acceptance')
            or assignment.get('dependencies')!=job.get('requires') or assignment.get('action')!=job.get('action')):
            errors.append('Scene assignment/test trace mismatch '+key)
        if (row.get('status')!='blocked' or job.get('status')!='blocked'
            or assignment.get('state')!='draft' or test.get('state')!='draft'
            or row.get('evidence') or queue.get(key,{}).get('canonDisposition')!='pending'
            or spec.get('status')!='source_review_blocked'):
            errors.append('Unverified scene improperly promoted '+key)
    expected_gaps={(mid,i,e['scene']):(e.get('objectiveText'),e.get('sceneType'))
                   for mid in (11,12) for i,e in enumerate(records[mid]['objectiveReview']['sceneCoverage'],1)}
    gaps=recovered.get('heading_only_gaps',[])
    actual={(g.get('mission'),g.get('ordinal'),g.get('scene')):(g.get('objective_text'),g.get('scene_type')) for g in gaps}
    if expected_gaps!=actual or len(gaps)!=len(actual) or any(g.get('status')!='source_action_missing' for g in gaps):
        errors.append('M11/M12 missing-action inventory drift')
    if records[11].get('homeReturnAfter') is not False or records[12].get('homeReturnAfter') is not True:
        errors.append('M11/M12 approved home-return conflict')
    return errors
