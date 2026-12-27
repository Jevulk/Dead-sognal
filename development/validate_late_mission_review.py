"""Validate late campaign review trace, not gameplay readiness."""
def validate_late_review(registry,tasks,trace,continuity,dialogue,geography,master,semantic_queue):
    errors=[]
    data=trace.get('late_mission_batch_11',{})
    rows={x['id']:x for x in registry};jobs={x['id']:x for x in tasks}
    qs={x['id']:x for x in semantic_queue['items']}
    ms={x['id']:x for x in continuity['missions']}
    mt={x['mission']:x for x in trace['missions']}
    refs={int(x['index']):x for x in dialogue}
    reviewed=data.get('reviewed_requirements',[])
    if len(reviewed)!=24 or len(set(reviewed))!=24 or not set(reviewed)<=rows.keys():
        errors.append('Late mission review coverage mismatch')
    new={k for k in rows if k.startswith('DS-LATE-')}
    if len(new)!=9 or new!=set(data.get('new_requirements',[])):
        errors.append('Late mission new source coverage mismatch')
    seen={}
    def acyclic(job,visiting):
        if job in visiting: return False
        if job in seen: return seen[job]
        if job not in jobs:return False
        resolved=all(acyclic(d,visiting|{job}) for d in jobs[job].get('requires',[]))
        seen[job]=resolved
        return resolved
    for k in reviewed:
        r=rows.get(k,{});j=jobs.get('ENG-'+k,{})
        spec=r.get('late_engineering_review',{})
        if (not spec.get('cases') or not spec.get('remaining') or spec.get('runtime_verified') is not False
            or any(not all(x.get(f) for f in ('case','given_when','expected')) for x in spec.get('cases',[]))):
            errors.append('Missing late mission case '+k)
        if (r.get('status')!='blocked' or j.get('status')!='blocked' or r.get('evidence')
            or r.get('assignment',{}).get('state')!='draft' or r.get('test',{}).get('state')!='draft'
            or qs.get(k,{}).get('engineeringDisposition')!='specified_blocked'):
            errors.append('Unverified late mission work promoted '+k)
        deps=['ENG-'+i for i in spec.get('dependency_requirements',[])]
        if (j.get('late_engineering_review')!=spec or j.get('requires')!=deps or r.get('assignment',{}).get('dependencies')!=deps
            or j.get('test_id')!=r.get('test',{}).get('id') or j.get('requirement')!=k or j.get('acceptance')!=r.get('test',{}).get('expected')
            or not acyclic('ENG-'+k,set())):
            errors.append('Late mission trace/dependency drift '+k)
        if k in new:
            mid=r.get('mission');eid=r.get('scene_evidence_id')
            source=next((e for e in ms.get(mid,{}).get('objectiveReview',{}).get('sceneCoverage',[]) if e.get('evidenceId')==eid),None) if eid else None
            if (eid and (not source or source['sourceAction']!=r.get('source_clause') or source['approvalStatus']!=r.get('source_approval_status'))) or (not eid and r.get('source_clause','') not in master) or k not in mt.get(mid,{}).get('requirement_ids',[]):
                errors.append('Late mission source drift '+k)
    expected={(mid,e['evidenceId']):(e['sourceAction'],e['approvalStatus']) for mid in (13,14,16,17,18) for e in ms[mid]['objectiveReview']['sceneCoverage']}
    anchors=data.get('source_anchors',[])
    actual={(x.get('mission'),x.get('evidence_id')):(x.get('source_action'),x.get('source_approval_status')) for x in anchors}
    if expected!=actual or len(anchors)!=len(actual) or any(not x.get('requirement_ids') or not set(x['requirement_ids'])<=rows.keys() or x.get('status')!='source_anchored_not_executed' for x in anchors):
        errors.append('Late mission source anchor coverage drift')
    heads=data.get('heading_only',[])
    if [x.get('scene') for x in heads]!=[e['scene'] for e in ms[15]['objectiveReview']['sceneCoverage']] or any(x.get('status')!='heading_only_exact_action_missing' for x in heads):
        errors.append('M15 headings improperly promoted')
    expected_dates={13:(2043,'winter',True),14:(2044,'fall',True),15:(2045,'early winter',True),16:(2045,'same winter',False),17:(2046,'late winter',True),18:(2047,'spring',True)}
    if any((ms[mid]['year'],ms[mid]['season'],ms[mid]['homeReturnAfter'])!=v for mid,v in expected_dates.items()):
        errors.append('Late mission chronology drift')
    if ms[16]['title']!='Six Answers' or ms[17]['title']!='The Return Run':
        errors.append('Late mission title drift')
    if ms[13].get('officerContinuityReview')!=ms[17].get('officerContinuityReview') or not ms[13].get('officerContinuityReview',{}).get('constraint'):
        errors.append('Relief officer continuity mismatch')
    gates={x.get('mission'):x['knowledge'] for x in continuity['knowledgeGates']['rules'] if x.get('mission')}
    if not all(s in gates.get(mid,'') for mid,s in [(13,'questions HAVEN hostility'),(16,'Ellis orders Nexus deployment afterward'),(18,'explicit HAVEN alliance')]):
        errors.append('Recognition/alliance gate drift')
    expected_route={17:['Fort Resolute','Refuge','Interchange','Blackwood Forest','Interchange','Refuge'],18:['Mercer residence','Refuge','Interchange','Cedar Crossing','Brookhaven']}
    topology={x['mission']:x['route'] for x in geography['approvedRouteTopology']}
    if any(ms[mid].get('route')!=route or topology.get(mid)!=route for mid,route in expected_route.items()):
        errors.append('Approved route topology drift')
    expected_lines=[('Jack',"You could've walked away."),('Guardian','Civilian survival remained the priority.'),('Jack','Even if it meant losing yourself?'),('Guardian','Yes.'),('Jack','Then help me find my family.'),('Guardian','I will.')]
    observed=[(refs.get(i,{}).get('Speaker'),refs.get(i,{}).get('Line')) for i in range(149,155)]
    if observed!=expected_lines or any(refs.get(i,{}).get('Approval')!='Approved' or refs.get(i,{}).get('Mission')!='18' for i in range(149,155)):
        errors.append('M18 approved alliance dialogue drift')
    return errors
