// R31: fictional review fixture for approved identification mechanic.
// Nothing in this fixture is a production vehicle identity or family-location evidence.
(function(root,factory){if(typeof module!=='undefined'&&module.exports)module.exports=factory();else root.m20Identification=factory()})(typeof globalThis!=='undefined'?globalThis:this,function(){
 const version='R31-fixture-v1',report={suffix:'472',seal:'S18',fleet:'F-12',meaning:'Refuge report excerpt (illustrative)'};
 const transfers=[
  {id:'T1',fleet:'F-12',plate:'MED-A-3472',seal:'S27'},
  {id:'T2',fleet:'F-31',plate:'MED-B-3472',seal:'S18'},
  {id:'T3',fleet:'F-12',plate:'MED-C-8106',seal:'S18'}];
 const inspections=[
  {id:'I1',fleet:'F-31',plate:'MED-A-3472',seal:'S27'},
  {id:'I2',fleet:'F-12',plate:'MED-C-8106',seal:'S18'},
  {id:'I3',fleet:'F-08',plate:'MED-B-3472',seal:'S18'},
  {id:'I4',fleet:'F-31',plate:'MED-D-4472',seal:'S18'}];
 const clone=x=>JSON.parse(JSON.stringify(x)),fail=m=>{throw Error(m)};
 function classify(t,i){
  const a=transfers.find(x=>x.id===t),b=inspections.find(x=>x.id===i);
  if(!a||!b)fail('Choose one transfer record and one inspection record.');
  if(a.plate!==b.plate)return 'plate-mismatch';
  if(!a.plate.endsWith(report.suffix))return 'trace-mismatch';
  if(a.seal!==report.seal||b.seal!==report.seal)return 'seal-mismatch';
  return 'match';
 }
 function initial(){return {version,attempts:0,transfer:null,inspection:null,result:null}}
 function validate(s){
  if(!s||Object.keys(s).sort().join(',')!=='attempts,inspection,result,transfer,version'||s.version!==version||!Number.isSafeInteger(s.attempts)||s.attempts<0)fail('Identification rehearsal checkpoint invalid');
  if(s.attempts===0){if(s.transfer!==null||s.inspection!==null||s.result!==null)fail('Identification rehearsal checkpoint invalid')}
  else if(classify(s.transfer,s.inspection)!==s.result)fail('Identification rehearsal checkpoint invalid');
  return s;
 }
 function submit(s,t,i){validate(s);if(s.result==='match')return clone(s);const result=classify(t,i);return validate({version,attempts:s.attempts+1,transfer:t,inspection:i,result})}
 function view(s){validate(s);return {...clone(s),matched:s.result==='match',fixturePlate:s.result==='match'?transfers.find(x=>x.id===s.transfer).plate:null}}
 return {initial,validate,submit,view,records:()=>clone({report,transfers,inspections}),classify};
});
