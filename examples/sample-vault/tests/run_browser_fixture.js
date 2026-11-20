/* Local DOM integration only. The URL adapter below is a test double, never a Flow page. */
const assert = require('node:assert').strict;
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
if(state.page.url()!==state.fixtureLocalUrl)throw new Error('This fixture runner requires its exact localhost page');
const localPage=state.page;
const testPage=new Proxy(localPage,{get(target,key){
  if(key==='url')return ()=>{if(target.url()!==state.fixtureLocalUrl)throw new Error('Fixture page left localhost');return state.fixtureProjectUrl;};
  const value=target[key];return typeof value==='function'?value.bind(target):value;
}});
const op=state.flowOps.forPage({page:testPage,projectDir:state.fixtureRoot,projectUrl:state.fixtureProjectUrl,snapshot:args=>snapshot({...args,page:localPage}),getLatestLogs:args=>getLatestLogs({...args,page:localPage,sinceLastCall:true}),emit:result=>{fs.appendFileSync(path.join(state.fixtureRoot,'observations.jsonl'),JSON.stringify(result)+'\n');console.log({step:result.step,logs:result.logs});}});
const digest=crypto.createHash('sha256').update(state.fixturePrompt).digest('hex');
const input={file:'prompt.txt',sha256:digest};
const box=localPage.getByRole('textbox',{name:'What do you want to create?',exact:true});
state.fixtureChecks ||= [];
const checked=name=>{state.fixtureChecks.push(name);console.log('PASS',name);};
state.fixturePhase ||= 0;
if(state.fixturePhase===0){
  assert.equal((await op.fillPrompt(input)).dry_run,true);assert.equal(await box.innerText(),'');checked('default prompt call leaves DOM unchanged');
  await op.fillPrompt({...input,execute:true});assert.equal((await box.innerText()).replace(/\s+/g,' ').trim(),state.fixturePrompt.replace(/\s+/g,' ').trim());checked('multiline prompt round-trip');
  const events=await localPage.getByLabel('Local input events').innerText();assert.equal(/"key":"Enter"/.test(events),false);assert.equal(await localPage.getByRole('status',{name:'Local submit count'}).innerText(),'0');checked('local multiline fill generated no Enter or submission');
}else if(state.fixturePhase===1){
  const events=await localPage.getByLabel('Local input events').innerText();assert.equal((await op.fillPrompt({...input,execute:true})).already_present,true);assert.equal(await localPage.getByLabel('Local input events').innerText(),events);checked('repeated identical fill has no input events');
  assert.equal((await op.attachImage({optionName:'Synthetic reference Image',reference:state.fixtureReference})).dry_run,true);assert.equal(await localPage.getByRole('img',{name:'Ingredient image'}).count(),0);checked('default attachment call leaves DOM unchanged');
  await op.attachImage({optionName:'Synthetic reference Image',reference:state.fixtureReference,execute:true});assert.equal((await op.attachImage({optionName:'Synthetic reference Image',reference:state.fixtureReference,execute:true})).already_attached,true);checked('reference attachment identity and idempotency');
}else if(state.fixturePhase===2){
  await op.setProfile({...state.fixtureProfile,duration:6},{execute:true});assert.equal(await localPage.getByRole('slider',{name:'Length'}).inputValue(),'3');checked('indexed native slider changes to displayed six seconds');
  await op.setProfile(state.fixtureProfile,{execute:true});assert.equal(await localPage.getByRole('slider',{name:'Length'}).inputValue(),'5');checked('indexed profile restored to displayed eight seconds');
  await op.setProfile({...state.fixtureProfile,resolution:'360p'},{execute:true});assert.equal(await localPage.getByRole('radio',{name:'360p 360p generates faster at lower resolution',exact:true}).isChecked(),true);checked('360p resolves the full observed accessible label');
  await op.setProfile(state.fixtureProfile,{execute:true});checked('720p profile restored before approved dispatch');
}else if(state.fixturePhase===3){
  const options={approvalFile:'approval.json',shotId:'S01'};
  assert.equal((await op.prepareSubmission(options)).valid,true);checked('real DOM profile, prompt, reference and quote preflight');
  await op.submitOnce({...options,execute:true});assert.equal(await localPage.getByRole('status',{name:'Local submit count'}).innerText(),'1');checked('one local fixture dispatch with durable marker');
  assert.equal(JSON.parse(fs.readFileSync(path.join(state.fixtureRoot,'project.json'))).reconciliation_required,true);checked('committed local dispatch requires reconciliation');
  await assert.rejects(op.submitOnce({...options,execute:true}),/already attempted/);assert.equal(await localPage.getByRole('status',{name:'Local submit count'}).innerText(),'1');checked('repeated local dispatch denied');
}else if(state.fixturePhase===4){
  fs.writeFileSync(path.join(state.flowBrainRoot,'references/operator/runtime-status.json'),JSON.stringify({live_input_enabled:false,live_dispatch_enabled:false}));
  await assert.rejects(op.fillPrompt({...input,execute:true}),/Live input is blocked/);await assert.rejects(op.submitOnce({approvalFile:'approval.json',shotId:'S01',execute:true}),/Live dispatch is blocked/);checked('revoked runtime denies input and dispatch');
  const report={passed:true,evidence_class:'real-Chromium-local-DOM-with-URL-test-double',checks:state.fixtureChecks,tests:state.fixtureChecks.length,actual_origin:'http://127.0.0.1:8769',external_requests_blocked:state.fixtureBlockedRequests,real_provider_calls:0,real_credit_spend:0,limits:'Synthetic DOM and file authority; no live Flow input or generation. URL adapter does not test service route identity.'};
  fs.writeFileSync(path.join(state.fixtureRoot,'result.json'),JSON.stringify(report,null,2)+'\n');console.log(report);
}else throw new Error('Fixture is already complete; inspect result without replaying actions');
state.fixturePhase++;
