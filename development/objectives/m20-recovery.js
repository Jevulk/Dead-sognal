// R32 bounded local Refuge recovery rehearsal. Proposed local metres, not atlas coordinates.
(function(root,factory){if(typeof module!=='undefined'&&module.exports)module.exports=factory();else root.m20Recovery=factory()})(typeof globalThis!=='undefined'?globalThis:this,function(){
 const version='R32-recovery-v1',clone=x=>JSON.parse(JSON.stringify(x)),fail=m=>{throw Error(m)};
 const layout={frame:[58,36],yard:[12,4,56,32],gate:[12,16,12,22],approach:[0,16,12,22],lane:[0,16,53,22],pad:[43,15,53,24],vehicleSize:[5.5,2.3],workshop:[45,24,55,30],fittings:[[18,6,26,12],[31,26,39,30]],drive:[[7,19],[15,19],[31,19],[48,19]]};
 const stages=[
 ['review-opportunity','Establish the transport recovery opportunity','Review service handoff',[2,19],[7,19],false,'A supply-network contact reports the matching vehicle held at the Refuge service approach for an inspection handoff.'],
 ['approach-plate','Reach the medical transport','Approach vehicle plate',[2,19],[7,19],false,'Follow the local approach and stop beside the vehicle.'],
 ['check-plate','Verify the physical vehicle plate','Compare permanent plate',[6,20.8],[7,19],false,'Check the permanent fixture plate against the matched sample record.'],
 ['approach-seal','Inspect the transport service seal','Walk to inspection seal',[6,20.8],[7,19],false,'Move around the stationary vehicle to its service seal.'],
 ['check-seal','Corroborate the inspection seal','Compare service seal',[4,20.8],[7,19],false,'Confirm the independent sample inspection seal before accessing the vehicle.'],
 ['approach-cab','Take custody of the verified transport','Approach driver door',[4,20.8],[7,19],false,'The staged service handoff authorizes access.'],
 ['enter-cab','Enter the medical transport','Enter cab',[8.6,20.8],[7,19],false,'Enter from the side and use the local service approach.'],
 ['drive-gate','Bring the transport through the yard gate','Drive through gate',[7,19],[7,19],true,'Single service access; no new regional road.'],
 ['drive-lane','Move the transport along the service lane','Drive along lane',[15,19],[15,19],true,'Keep the vehicle within the clear service lane.'],
 ['drive-pad','Park the transport at the playback station','Approach service pad',[31,19],[31,19],true,'Position the transport beside the compatible service equipment.'],
 ['park','Secure the transport on the service pad','Park and secure',[48,19],[48,19],true,'Park before exiting the cab.'],
 ['exit-cab','Exit the parked transport','Exit cab',[48,19],[48,19],false,'Dismount beside the stationary vehicle.'],
 ['approach-interface','Approach the playback interface','Walk to service interface',[49.6,20.8],[48,19],false,'Reach the adjacent local service equipment.'],
 ['connect-recorder','Connect the onboard recorder','Connect recorder',[50,24],[48,19],false,'Connect the transport recorder for transport-record inspection only; no Claire footage or delivery path is implied.'],
 ['test-interface','Confirm playback equipment is ready','Test connection',[50,24],[48,19],false,'Verify transport connection and separate rehearsal playback readiness only. The physical source of the captivity video is unverified; do not start footage.'],
 [null,'Playback ready · encounter staging pending','Playback ready',[50,24],[48,19],false,'Stop here. Battle and automatic postbattle video remain future work.']
 ].map(([event,objective,action,jack,van,driving,detail])=>({event,objective,action,jack,van,driving,detail}));
 function initial(){return {version,history:[]}}
 function validate(s){if(!s||Object.keys(s).sort().join(',')!=='history,version'||s.version!==version||!Array.isArray(s.history)||s.history.length>=stages.length||!s.history.every((e,i)=>e===stages[i].event))fail('Recovery rehearsal checkpoint invalid');return s}
 function advance(s,event){validate(s);const expected=stages[s.history.length].event;if(!expected||event!==expected)fail('Complete the current local objective first');return validate({version,history:[...s.history,event]})}
 function view(s){validate(s);const i=s.history.length,stage=stages[i];return {...clone(s),...clone(stage),started:i>0,ready:stage.event===null,step:i,total:stages.length-1,playbackReady:stage.event===null,videoPlayed:false,productionLocation:null}}
 return {initial,validate,advance,view,layout:()=>clone(layout)};
});
