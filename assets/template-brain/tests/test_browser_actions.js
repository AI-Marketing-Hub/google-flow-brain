/* Offline adversarial tests. All page interactions below are mocks, with no provider access. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const vm = require('node:vm');
const crypto = require('node:crypto');
const ROOT = path.resolve(__dirname, '..');
const hash = value => crypto.createHash('sha256').update(value).digest('hex');
const code = fs.readFileSync(path.join(ROOT, 'scripts/flow_browser_actions.js'), 'utf8');
let tests = 0;
async function test(name, fn) { await fn(); tests++; }
function fixture() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'flow-browser-guard-'));
  const save = (name, value) => { fs.writeFileSync(path.join(dir, name), typeof value === 'string' ? value : JSON.stringify(value)); };
  save('reference.png', 'synthetic image bytes');
  const reference = { file: 'reference.png', sha256: hash('synthetic image bytes'), native_media_id: '11111111-1111-4111-8111-111111111111' };
  const prompt = 'A synthetic test scene.\n\nSound: Quiet room tone.';
  save('prompt.txt', prompt);
  const profile = { media: 'Video', type: 'Ingredients', modelLabel: 'Omni 1.2 Flash', aspect: '16:9', resolution: '720p', duration: 8, outputs: 1 };
  const plan = { version: 1, profile: { model: 'omni-flash-1.2', aspect: '16:9', resolution: '720p' }, assets: { ref: { file: reference.file, sha256: reference.sha256 } }, shots: [{ id: 'S01', mode: 'references', duration: 8, outputs: 1, references: ['ref'], prompt: 'A synthetic test scene.', audio: 'Quiet room tone.' }] };
  save('production-plan.json', plan);save('preflight.json', { valid: true, plan_sha256: 'b'.repeat(64) });save('project.json', { generation_authorized: true, approval_consumed: false, reconciliation_required: false });
  const url = 'https://flow.google.com/project/00000000-0000-4000-8000-000000000000';
  const approval = { version: 1, id: 'offline-mock-approval', status: 'approved', authority: 'explicit-user', user_message: 'Synthetic fixture authority for a mocked page only', project_url: url, retry_limit: 0, plan_file: 'production-plan.json', plan_file_sha256: hash(fs.readFileSync(path.join(dir, 'production-plan.json'))), preflight_file: 'preflight.json', preflight_file_sha256: hash(fs.readFileSync(path.join(dir, 'preflight.json'))), plan_semantic_sha256: 'b'.repeat(64), max_credits: 24, shots: [{ id: 'S01', take: 'T01', prompt_file: 'prompt.txt', prompt_sha256: hash(prompt), quoted_credits: 24, references: [reference], profile }] };
  save('approval.json', approval);
  const data = { prompt, profile: { ...profile }, native: reference.native_media_id, quote: 24, settingsOpen: true, submitted: 0, throwOnSubmit: false, aria: true, observations: [] };
  const loc = (role, name) => ({
    count: async () => role === 'radio' && !['Video','Image','Ingredients','Frames','16:9','9:16','720p','360p 360p generates faster at lower resolution','x1','x2','x3','x4'].includes(name) ? 0 : 1,
    isChecked: async () => [data.profile.media, data.profile.type, data.profile.aspect, data.profile.resolution === '360p' ? '360p 360p generates faster at lower resolution' : data.profile.resolution, 'x' + data.profile.outputs].includes(name),
    innerText: async () => role === 'textbox' ? data.prompt : role === 'link' ? data.quote + ' credits' : role === 'button' && name === 'Select model family' ? data.profile.modelLabel : String(name),
    getAttribute: async attr => role === 'img' ? 'https://flow-content.google/image/' + data.native + '?private=ephemeral' : role === 'slider' ? ({ 'aria-valuenow': data.aria ? String(data.profile.duration) : null, 'aria-valuemin': data.aria ? '3' : null, 'aria-valuemax': data.aria ? '15' : null, min: '3', max: '15', step: '1' }[attr] ?? null) : null,
    inputValue: async () => String(data.profile.duration),
    fill: async text => { data.prompt = text; },
    click: async (options = {}) => {
      if (options.trial) { if (data.onTrial) data.onTrial();return; }
      if (role === 'radio' && name === '360p 360p generates faster at lower resolution') data.profile.resolution = '360p';
      if (role === 'radio' && name === '720p') data.profile.resolution = '720p';
      if (role === 'button' && name === 'Settings trigger') data.settingsOpen = !data.settingsOpen;
      if (role === 'button' && name === 'Start generation') {
        data.submitted++;
        const rows = fs.readFileSync(path.join(dir, 'submissions.jsonl'), 'utf8');assert.match(rows, /submit-click-started/);
        if (data.throwOnSubmit) throw new Error('Mock response lost after dispatch');
      }
    },
    press: async key => { data.profile.duration += key === 'ArrowRight' ? 1 : -1; },
    waitFor: async () => {},
    evaluate: async fn => fn(await loc(role,name).elementHandle()),
    elementHandle: async () => ({
      isConnected:true,
      ownerDocument:{querySelectorAll:()=>Array.from({length:data.referenceCount??1},()=>({getAttribute:()=> 'https://flow-content.google/image/'+data.native}))},
      get innerText(){return role==='textbox'?data.prompt:String(name);},
      get textContent(){return role==='link'?data.quote+' credits':role==='button'&&name==='Select model family'?data.profile.modelLabel:String(name);},
      get checked(){return [data.profile.media,data.profile.type,data.profile.aspect,data.profile.resolution==='360p'?'360p 360p generates faster at lower resolution':data.profile.resolution,'x'+data.profile.outputs].includes(name);},
      get value(){return String(data.indexed ? data.profile.duration-3 : data.profile.duration);},
      get parentElement(){return data.indexed && !data.noDurationDisplay ? {textContent:'Length '+data.profile.duration+' Sec',parentElement:null} : null;},
      disabled:false,
      getAttribute: attr => role==='img'?'https://flow-content.google/image/'+data.native+'?private=ephemeral':role==='slider'?({'aria-valuenow':data.indexed?null:(data.aria?String(data.profile.duration):null),min:data.indexed?'0':'3',max:data.indexed?'12':'15',step:'1'}[attr]??null):role==='radio'&&attr==='aria-checked'?String([data.profile.media,data.profile.type,data.profile.aspect,data.profile.resolution==='360p'?'360p 360p generates faster at lower resolution':data.profile.resolution,'x'+data.profile.outputs].includes(name)):null,
      click: options => loc(role,name).click(options)
    }),
    nth: () => loc(role, name)
  });
  const page = { evaluate:async(fn,arg)=>fn(arg), url: () => url, getByRole: (role, opts) => loc(role, opts.name) };
  const ctx = { page, projectDir: dir, projectUrl: url, snapshot: async () => 'Synthetic browser observation', getLatestLogs: async () => [], emit: observation => data.observations.push(observation) };
  const pack = path.join(dir, 'mock-pack');fs.mkdirSync(path.join(pack, 'references/operator'), { recursive: true });fs.writeFileSync(path.join(pack, 'references/catalog.json'), '{}');fs.writeFileSync(path.join(pack, 'references/operator/runtime-status.json'), JSON.stringify({ live_input_enabled: true, live_dispatch_enabled: true }));
  const state = { flowBrainRoot: pack };const sandboxRequire = name => name === 'node:fs' ? new Proxy(fs, {get(target,key){return ['openSync','closeSync','mkdtempSync'].includes(key)?undefined:target[key];}}) : require(name);vm.runInNewContext(code, { state, require: sandboxRequire, Buffer, URL, console });
  const op = state.flowOps.forPage(ctx);
  return { dir, pack, save, approval, plan, reference, prompt, data, op, ctx, close: () => fs.rmSync(dir, { recursive: true, force: true }) };
}
async function withFixture(fn) { const f = fixture(); try { await fn(f); } finally { f.close(); } }
async function denied(change, pattern) { await withFixture(async f => { change(f);await assert.rejects(f.op.submitOnce({ approvalFile: 'approval.json', shotId: 'S01', execute: true }), pattern);assert.equal(f.data.submitted, 0); }); }
function secondShot(f) {
  f.approval.max_credits=48;f.approval.shots.push({...f.approval.shots[0],id:'S02'});f.plan.shots.push({...f.plan.shots[0],id:'S02'});
  f.save('production-plan.json',f.plan);f.approval.plan_file_sha256=hash(fs.readFileSync(path.join(f.dir,'production-plan.json')));f.save('approval.json',f.approval);
}
function reconcileFixture(f,actualCredits=24) {
  const key=hash(f.approval.id+'\nS01\nT01');const evidence='Operator-reported synthetic billing and result observation';f.save('reconcile-evidence.txt',evidence);
  const row={version:2,event:'submission-reconciled',approval:f.approval.id,shot:'S01',take:'T01',billing_known:true,actual_credits:actualCredits,outcome:'completed',native_media_id:f.reference.native_media_id,recorded_by:'synthetic operator',evidence_file:'reconcile-evidence.txt',evidence_sha256:hash(evidence),dispatch_marker_sha256:hash(fs.readFileSync(path.join(f.dir,'.operator-locks',key+'.json')))};
  fs.appendFileSync(path.join(f.dir,'submissions.jsonl'),JSON.stringify(row)+'\n');f.save('project.json',{generation_authorized:true,approval_consumed:false,reconciliation_required:false});
}
(async () => {
  await test('default path is dry-run', () => withFixture(async f => { const r = await f.op.submitOnce({ approvalFile: 'approval.json', shotId: 'S01' });assert.equal(r.execution_enabled, false);assert.equal(f.data.submitted, 0);assert.equal(fs.existsSync(path.join(f.dir, '.operator-locks')), false); }));
  await test('dispatch reservation precedes exactly one mock click', () => withFixture(async f => { await f.op.submitOnce({ approvalFile: 'approval.json', shotId: 'S01', execute: true });assert.equal(f.data.submitted, 1);await assert.rejects(f.op.submitOnce({ approvalFile: 'approval.json', shotId: 'S01', execute: true }), /already attempted/);assert.equal(f.data.submitted, 1); }));
  await test('uncertain dispatch is never retried', () => withFixture(async f => { f.data.throwOnSubmit = true;await assert.rejects(f.op.submitOnce({ approvalFile: 'approval.json', shotId: 'S01', execute: true }), /Mock response lost/);await assert.rejects(f.op.submitOnce({ approvalFile: 'approval.json', shotId: 'S01', execute: true }), /already attempted/);assert.equal(f.data.submitted, 1);assert.match(fs.readFileSync(path.join(f.dir, 'submissions.jsonl'), 'utf8'), /submission-uncertain/); }));
  await test('consumed approval denies dispatch', () => denied(f => f.save('project.json', { generation_authorized: true, approval_consumed: true }), /consumed/));
  await test('draft approval denies dispatch', () => denied(f => { f.approval.status = 'draft';f.save('approval.json', f.approval); }, /approval is missing/));
  await test('changed quote denies dispatch', () => denied(f => { f.data.quote = 25; }, /quote changed/));
  await test('changed draft prompt denies dispatch', () => denied(f => { f.data.prompt += ' Changed'; }, /Draft prompt differs/));
  await test('changed prompt file denies dispatch', () => denied(f => f.save('prompt.txt', 'Changed bytes'), /File hash changed/));
  await test('changed source plan denies dispatch', () => denied(f => f.save('production-plan.json', { bad: true }), /File hash changed/));
  await test('wrong native reference denies dispatch', () => denied(f => { f.data.native = '22222222-2222-4222-8222-222222222222'; }, /native image identity differs/));
  await test('changed local reference denies dispatch', () => denied(f => f.save('reference.png', 'Changed bytes'), /File hash changed/));
  await test('changed output count denies dispatch', () => denied(f => { f.data.profile.outputs = 2; }, /Selected setting differs/));
  await test('previous reservations enforce the budget', () => denied(f => f.save('submissions.jsonl', JSON.stringify({ event: 'submit-click-started', approval: f.approval.id, shot: 'OTHER', take: 'T01', quote_credits: 24 }) + '\n'), /budget exceeded/));
  await test('unknown previous charge is never treated as zero', () => denied(f => f.save('submissions.jsonl', JSON.stringify({ event: 'submit-click-started', approval: f.approval.id, shot: 'OTHER', take: 'T01', quote_credits: null }) + '\n'), /reservation is unknown/));
  await test('profile object key order has no meaning', () => withFixture(async f => { f.approval.shots[0].profile = Object.fromEntries(Object.entries(f.approval.shots[0].profile).reverse());f.save('approval.json', f.approval);assert.equal((await f.op.prepareSubmission({ approvalFile: 'approval.json', shotId: 'S01' })).valid, true); }));
  await test('native range value works without explicit ARIA values', () => withFixture(async f => { f.data.aria = false;const r = await f.op.setProfile(f.approval.shots[0].profile, { execute: true });assert.equal(r.quote, 24); }));
  await test('native range bounds support checked duration changes', () => withFixture(async f => { f.data.aria = false;await f.op.setProfile({ ...f.approval.shots[0].profile, duration: 6 }, { execute: true });assert.equal(f.data.profile.duration, 6);assert.equal(f.data.observations.length, 2); }));
  await test('path traversal cannot read a prompt', () => withFixture(async f => { await assert.rejects(f.op.fillPrompt({ file: '../outside.txt', sha256: '0'.repeat(64) }), /escapes its boundary/); }));
  await test('nested symlink cannot create output outside project', () => withFixture(async f => { const external = fs.mkdtempSync(path.join(os.tmpdir(), 'flow-outside-'));try { fs.symlinkSync(external, path.join(f.dir, 'escape'));await assert.rejects(f.op.downloadOriginal({ editorAssetId: 'unused', destination: 'escape/new/sub/file.mp4' }), /Symlink escapes/);assert.equal(fs.existsSync(path.join(external, 'new')), false); } finally { fs.rmSync(external, { recursive: true, force: true }); } }));
  await test('concurrent takes cannot both spend a single-take budget', () => withFixture(async f => {
    const second = { ...f.approval.shots[0], id: 'S02' };f.approval.shots.push(second);f.plan.shots.push({ ...f.plan.shots[0], id: 'S02' });f.save('production-plan.json', f.plan);f.approval.plan_file_sha256 = hash(fs.readFileSync(path.join(f.dir, 'production-plan.json')));f.save('approval.json', f.approval);
    const results = await Promise.allSettled(['S01', 'S02'].map(shotId => f.op.submitOnce({ approvalFile: 'approval.json', shotId, execute: true })));
    assert.equal(results.filter(r => r.status === 'fulfilled').length, 1);assert.equal(f.data.submitted, 1);
  }));
  await test('default input plan does not touch the live page', () => withFixture(async f => {const result=await f.op.fillPrompt({file:'prompt.txt',sha256:hash(f.prompt)});assert.equal(result.dry_run,true);assert.equal(f.data.observations.length,0);assert.equal(f.data.submitted,0);}));
  await test('retained runtime incident blocks live input and dispatch', () => withFixture(async f => {fs.writeFileSync(path.join(f.pack,'references/operator/runtime-status.json'),JSON.stringify({live_input_enabled:false,live_dispatch_enabled:false}));await assert.rejects(f.op.fillPrompt({file:'prompt.txt',sha256:hash(f.prompt),execute:true}),/Live input is blocked/);await assert.rejects(f.op.submitOnce({approvalFile:'approval.json',shotId:'S01',execute:true}),/Live dispatch is blocked/);assert.equal(f.data.submitted,0);assert.equal(f.data.observations.length,0);}));
  await test('truthy strings cannot enable a blocked runtime', () => withFixture(async f => {fs.writeFileSync(path.join(f.pack,'references/operator/runtime-status.json'),JSON.stringify({live_input_enabled:'false',live_dispatch_enabled:'false'}));await assert.rejects(f.op.fillPrompt({file:'prompt.txt',sha256:hash(f.prompt),execute:true}),/Live input is blocked/);await assert.rejects(f.op.submitOnce({approvalFile:'approval.json',shotId:'S01',execute:true}),/Live dispatch is blocked/);assert.equal(f.data.submitted,0);assert.equal(f.data.observations.length,0);}));
  await test('string project authorization cannot permit a dispatch', () => denied(f => f.save('project.json', {generation_authorized:'false',approval_consumed:false,reconciliation_required:false}), /approval is absent/));
  await test('revoking dispatch during an observation prevents the click', () => withFixture(async f => {
    f.ctx.emit=() => fs.writeFileSync(path.join(f.pack,'references/operator/runtime-status.json'), JSON.stringify({live_input_enabled:true,live_dispatch_enabled:false}));
    f.op=(()=>{const state={flowBrainRoot:f.pack};vm.runInNewContext(code,{state,require,Buffer,URL,console});return state.flowOps.forPage(f.ctx);})();
    await assert.rejects(f.op.submitOnce({approvalFile:'approval.json',shotId:'S01',execute:true}), /Live dispatch is blocked/);assert.equal(f.data.submitted,0);
  }));
  await test('receipt changes during preparation prevent dispatch', () => withFixture(async f => {
    f.ctx.emit=() => {f.approval.id='replacement-receipt';f.save('approval.json',f.approval);};
    f.op=(()=>{const state={flowBrainRoot:f.pack};vm.runInNewContext(code,{state,require,Buffer,URL,console});return state.flowOps.forPage(f.ctx);})();
    await assert.rejects(f.op.submitOnce({approvalFile:'approval.json',shotId:'S01',execute:true}), /Approval changed/);assert.equal(f.data.submitted,0);
  }));
  await test('download requires expected media identity before any browser work', () => withFixture(async f => {
    await assert.rejects(f.op.downloadOriginal({editorAssetId:'11111111-1111-4111-8111-111111111111',destination:'output.mp4'}), /Expected media identity/);assert.equal(f.data.observations.length,0);
  }));
  await test('revoking input after focus prevents text mutation', () => withFixture(async f => {
    f.data.prompt='';f.ctx.emit=()=>fs.writeFileSync(path.join(f.pack,'references/operator/runtime-status.json'),JSON.stringify({live_input_enabled:false,live_dispatch_enabled:false}));
    const state={flowBrainRoot:f.pack};vm.runInNewContext(code,{state,require,Buffer,URL,console});const op=state.flowOps.forPage(f.ctx);
    await assert.rejects(op.fillPrompt({file:'prompt.txt',sha256:hash(f.prompt),execute:true}),/Live input is blocked/);assert.equal(f.data.prompt,'');
  }));
  await test('preflight validity must be a boolean', () => denied(f => {f.save('preflight.json',{valid:'false',plan_sha256:'b'.repeat(64)});f.approval.preflight_file_sha256=hash(fs.readFileSync(path.join(f.dir,'preflight.json')));f.save('approval.json',f.approval);}, /Preflight is not bound/));
  await test('unrelated media response cannot be saved as selected original', () => withFixture(async f => {
    const editor='11111111-1111-4111-8111-111111111111';let callback;let fetched=0;
    f.ctx.page.url=()=>f.approval.project_url+'/edit/'+editor;f.ctx.page.on=(event,fn)=>{callback=fn;};f.ctx.page.off=()=>{};
    f.ctx.page.waitForResponse=async()=>{const response={url:()=> 'https://flow-content.google/video/22222222-2222-4222-8222-222222222222',status:()=>200};callback(response);return response;};f.ctx.fetch=async()=>{fetched++;};
    const state={flowBrainRoot:f.pack};vm.runInNewContext(code,{state,require,Buffer,URL,console});const op=state.flowOps.forPage(f.ctx);
    await assert.rejects(op.downloadOriginal({editorAssetId:editor,destination:'output.mp4',expectedMediaId:editor}),/Original media identity differs/);assert.equal(fetched,0);assert.equal(fs.existsSync(path.join(f.dir,'output.mp4')),false);
  }));
  await test('quote drift during final actionability denies dispatch', () => withFixture(async f=>{f.data.onTrial=()=>{f.data.quote=48;};await assert.rejects(f.op.submitOnce({approvalFile:'approval.json',shotId:'S01',execute:true}),/quote changed/);assert.equal(f.data.submitted,0);}));
  await test('duration drift during final actionability denies dispatch', () => withFixture(async f=>{f.data.onTrial=()=>{f.data.profile.duration=6;};await assert.rejects(f.op.submitOnce({approvalFile:'approval.json',shotId:'S01',execute:true}),/Duration differs/);assert.equal(f.data.submitted,0);}));
  await test('project authorization revoked during final actionability denies dispatch', () => withFixture(async f=>{f.data.onTrial=()=>f.save('project.json',{generation_authorized:false,approval_consumed:false,reconciliation_required:true});await assert.rejects(f.op.submitOnce({approvalFile:'approval.json',shotId:'S01',execute:true}),/approval is absent/);assert.equal(f.data.submitted,0);}));
  await test('uncertain dispatch blocks another shot in the project', () => withFixture(async f=>{secondShot(f);f.data.throwOnSubmit=true;await assert.rejects(f.op.submitOnce({approvalFile:'approval.json',shotId:'S01',execute:true}),/Mock response lost/);assert.equal(JSON.parse(fs.readFileSync(path.join(f.dir,'project.json'))).reconciliation_required,true);f.data.throwOnSubmit=false;await assert.rejects(f.op.submitOnce({approvalFile:'approval.json',shotId:'S02',execute:true}),/reconciliation/);assert.equal(f.data.submitted,1);}));
  await test('a new receipt cannot bypass project-wide pending history', () => withFixture(async f=>{secondShot(f);await f.op.submitOnce({approvalFile:'approval.json',shotId:'S01',execute:true});f.approval.id='new-receipt';f.save('approval.json',f.approval);f.save('project.json',{generation_authorized:true,approval_consumed:false,reconciliation_required:false});await assert.rejects(f.op.submitOnce({approvalFile:'approval.json',shotId:'S02',execute:true}),/unresolved submission/);assert.equal(f.data.submitted,1);}));
  await test('reconciled first take allows the next separately budgeted take', () => withFixture(async f=>{secondShot(f);await f.op.submitOnce({approvalFile:'approval.json',shotId:'S01',execute:true});reconcileFixture(f);await f.op.submitOnce({approvalFile:'approval.json',shotId:'S02',execute:true});assert.equal(f.data.submitted,2);}));
  await test('known actual charges count against the next take budget', () => withFixture(async f=>{secondShot(f);await f.op.submitOnce({approvalFile:'approval.json',shotId:'S01',execute:true});reconcileFixture(f,36);await assert.rejects(f.op.submitOnce({approvalFile:'approval.json',shotId:'S02',execute:true}),/budget exceeded/);assert.equal(f.data.submitted,1);}));
  await test('orphan dispatch marker blocks a different receipt', () => withFixture(async f=>{const row={approval:'old',shot:'S00',take:'T01'};fs.mkdirSync(path.join(f.dir,'.operator-locks'));f.save('.operator-locks/'+hash('old\nS00\nT01')+'.json',row);await assert.rejects(f.op.submitOnce({approvalFile:'approval.json',shotId:'S01',execute:true}),/unresolved dispatch marker/);assert.equal(f.data.submitted,0);}));
  await test('360p uses the full observed accessible radio label', () => withFixture(async f=>{const profile={...f.data.profile,resolution:'360p'};await f.op.setProfile(profile,{execute:true});assert.equal(f.data.profile.resolution,'360p');assert.equal((await f.op.readProfile(profile)).quote,24);}));
  await test('reference insertion at final coherent read denies dispatch', () => withFixture(async f=>{let reads=0;const evaluate=f.ctx.page.evaluate;f.ctx.page.evaluate=async(fn,args)=>{if(++reads===2)f.data.referenceCount=2;return evaluate(fn,args);};await assert.rejects(f.op.submitOnce({approvalFile:'approval.json',shotId:'S01',execute:true}),/Reference count differs/);assert.equal(f.data.submitted,0);}));
  await test('output drift at final coherent read denies dispatch', () => withFixture(async f=>{let reads=0;const evaluate=f.ctx.page.evaluate;f.ctx.page.evaluate=async(fn,args)=>{if(++reads===2)f.data.profile.outputs=4;return evaluate(fn,args);};await assert.rejects(f.op.submitOnce({approvalFile:'approval.json',shotId:'S01',execute:true}),/Selected setting differs/);assert.equal(f.data.submitted,0);}));
  await test('incomplete returned history blocks another receipt', () => withFixture(async f=>{f.save('submissions.jsonl',JSON.stringify({event:'submit-click-returned',approval:'older',shot:'S00',take:'T01',outcome:'not-yet-reconciled'})+'\n');await assert.rejects(f.op.submitOnce({approvalFile:'approval.json',shotId:'S01',execute:true}),/unresolved submission/);assert.equal(f.data.submitted,0);}));
  await test('indexed native range uses its displayed seconds',()=>withFixture(async f=>{f.data.indexed=true;assert.equal((await f.op.readProfile(f.data.profile)).quote,24);const result=await f.op.submitOnce({approvalFile:'approval.json',shotId:'S01'});assert.equal(result.valid,true);assert.equal(f.data.submitted,0);}));
  await test('indexed duration changes translate display bounds and arrow steps',()=>withFixture(async f=>{f.data.indexed=true;await f.op.setProfile({...f.data.profile,duration:6},{execute:true});assert.equal(f.data.profile.duration,6);}));
  await test('unlabeled indexed range cannot be mistaken for seconds',()=>withFixture(async f=>{f.data.indexed=true;f.data.noDurationDisplay=true;await assert.rejects(f.op.readProfile(f.data.profile),/Duration differs/);await assert.rejects(f.op.submitOnce({approvalFile:'approval.json',shotId:'S01'}),/Duration differs/);assert.equal(f.data.submitted,0);}));
  await test('unlabeled ARIA-only indexed range is rejected coherently',()=>withFixture(async f=>{f.plan.shots[0].duration=5;f.data.profile.duration=5;f.approval.shots[0].profile.duration=5;f.save('production-plan.json',f.plan);f.approval.plan_file_sha256=hash(fs.readFileSync(path.join(f.dir,'production-plan.json')));f.save('approval.json',f.approval);const get=f.ctx.page.getByRole;f.ctx.page.getByRole=(role,opts)=>{const loc=get(role,opts);if(role==='slider'){const old=loc.elementHandle;loc.elementHandle=async()=>({...await old(),parentElement:null,getAttribute:name=>({'aria-valuenow':'5','aria-valuemin':'0','aria-valuemax':'12'}[name]??null)});}return loc;};await assert.rejects(f.op.submitOnce({approvalFile:'approval.json',shotId:'S01'}),/Duration differs/);assert.equal(f.data.submitted,0);}));
  await test('private project runtime override unlocks one project while canonical gate stays blocked', () => withFixture(async f => {
    fs.writeFileSync(path.join(f.pack, 'references/operator/runtime-status.json'), JSON.stringify({ live_input_enabled: false, live_dispatch_enabled: false }));
    f.save('runtime-override.json', { version: 1, project_url: f.approval.project_url, authorized_by: 'synthetic unit test', live_input_enabled: true, live_dispatch_enabled: true });
    const op = (() => { const state = { flowBrainRoot: f.pack }; vm.runInNewContext(code, { state, require, Buffer, URL, console }); return state.flowOps.forPage({ ...f.ctx, runtimeOverrideFile: 'runtime-override.json' }); })();
    await op.submitOnce({ approvalFile: 'approval.json', shotId: 'S01', execute: true });
    assert.equal(f.data.submitted, 1);
  }));
  await test('project runtime override rejects wrong project URL, synthetic flag, and path escape', () => withFixture(async f => {
    fs.writeFileSync(path.join(f.pack, 'references/operator/runtime-status.json'), JSON.stringify({ live_input_enabled: false, live_dispatch_enabled: false }));
    const makeOp = file => { const state = { flowBrainRoot: f.pack }; vm.runInNewContext(code, { state, require, Buffer, URL, console }); return state.flowOps.forPage({ ...f.ctx, runtimeOverrideFile: file }); };
    f.save('bad-url.json', { version: 1, project_url: 'https://flow.google.com/project/99999999-9999-4999-8999-999999999999', authorized_by: 'test', live_input_enabled: true, live_dispatch_enabled: true });
    await assert.rejects(makeOp('bad-url.json').submitOnce({ approvalFile: 'approval.json', shotId: 'S01', execute: true }), /different project URL/);
    f.save('synth.json', { version: 1, synthetic: true, project_url: f.approval.project_url, authorized_by: 'test', live_input_enabled: true, live_dispatch_enabled: true });
    await assert.rejects(makeOp('synth.json').submitOnce({ approvalFile: 'approval.json', shotId: 'S01', execute: true }), /malformed or synthetic/);
    await assert.rejects(makeOp('../escape.json').submitOnce({ approvalFile: 'approval.json', shotId: 'S01', execute: true }), /escapes its boundary/);
    assert.equal(f.data.submitted, 0);
  }));
  await test('native blob download verifies MP4 bytes, matches exact blob URL, and restores hook', () => withFixture(async f => {
    const editor = '11111111-1111-4111-8111-111111111111';
    const mp4 = Buffer.concat([Buffer.from([0x00, 0x00, 0x00, 0x18]), Buffer.from('ftypisom00000000', 'ascii')]);
    const expectedHash = hash(mp4);
    const fakeBlobUrl = 'blob:https://flow.google.com/mock-blob-1';
    let restored = false;
    const origCreate = () => fakeBlobUrl;
    const fakeWindow = {};
    const fakeURL = { createObjectURL: origCreate };
    class FakeBlob { constructor(buf) { this.buf = buf; } }
    class FakeFileReader { readAsDataURL(blob) { this.result = 'data:video/mp4;base64,' + blob.buf.toString('base64'); this.onload(); } }
    f.ctx.page.url = () => f.approval.project_url + '/edit/' + editor;
    f.ctx.page.on = () => {}; f.ctx.page.off = () => {};
    f.ctx.page.evaluate = async (fn, arg) => {
      const result = await vm.runInNewContext('(' + fn.toString() + ')(arg)', { window: fakeWindow, URL: fakeURL, Blob: FakeBlob, FileReader: FakeFileReader, Promise, Error, Map, String, arg });
      if (fakeURL.createObjectURL === origCreate && !fakeWindow.__flowBlobCapture) restored = true;
      return result;
    };
    f.ctx.page.waitForEvent = async event => {
      assert.equal(event, 'download');
      const created = fakeURL.createObjectURL(new FakeBlob(mp4));
      return { url: () => created, suggestedFilename: () => 'original.mp4' };
    };
    const state = { flowBrainRoot: f.pack }; vm.runInNewContext(code, { state, require, Buffer, URL, console });
    const op = state.flowOps.forPage(f.ctx);
    const res = await op.downloadOriginal({ editorAssetId: editor, destination: 'renders/out.mp4', expectedSha256: expectedHash, mode: 'blob' });
    assert.equal(res.download_mode, 'native-blob');
    assert.equal(res.sha256, expectedHash);
    assert.equal(res.suggested_filename, 'original.mp4');
    assert.equal(restored, true);
    assert.deepEqual(fs.readFileSync(path.join(f.dir, 'renders/out.mp4')), mp4);
  }));
  await test('native blob download rejects non-MP4 payload and still restores URL.createObjectURL', () => withFixture(async f => {
    const editor = '11111111-1111-4111-8111-111111111111';
    const badBytes = Buffer.from('not an mp4 file at all');
    const origCreate = () => 'blob:https://flow.google.com/bad-blob';
    const fakeWindow = {}; const fakeURL = { createObjectURL: origCreate };
    class FakeBlob { constructor(buf) { this.buf = buf; } }
    class FakeFileReader { readAsDataURL(blob) { this.result = 'data:text/plain;base64,' + blob.buf.toString('base64'); this.onload(); } }
    f.ctx.page.url = () => f.approval.project_url + '/edit/' + editor;
    f.ctx.page.on = () => {}; f.ctx.page.off = () => {};
    f.ctx.page.evaluate = async (fn, arg) => vm.runInNewContext('(' + fn.toString() + ')(arg)', { window: fakeWindow, URL: fakeURL, Blob: FakeBlob, FileReader: FakeFileReader, Promise, Error, Map, String, arg });
    f.ctx.page.waitForEvent = async () => ({ url: () => fakeURL.createObjectURL(new FakeBlob(badBytes)), suggestedFilename: () => 'bad.bin' });
    const state = { flowBrainRoot: f.pack }; vm.runInNewContext(code, { state, require, Buffer, URL, console });
    const op = state.flowOps.forPage(f.ctx);
    await assert.rejects(op.downloadOriginal({ editorAssetId: editor, destination: 'renders/bad.mp4', expectedSha256: hash(badBytes), mode: 'blob' }), /not an MP4/);
    assert.equal(fakeURL.createObjectURL, origCreate);
    assert.equal(fakeWindow.__flowBlobCapture, undefined);
    assert.equal(fs.existsSync(path.join(f.dir, 'renders/bad.mp4')), false);
  }));
  await test('inspectProject and waitForNewResult work passively without spending', () => withFixture(async f => {
    let calls = 0;
    f.ctx.page.evaluate = async () => {
      calls++;
      return calls === 1
        ? [{ title: 'Existing Take 1', media_type: 'video', has_video: true, has_image: false }]
        : [{ title: 'Existing Take 1', media_type: 'video', has_video: true, has_image: false }, { title: 'New Render 2', media_type: 'video', has_video: true, has_image: false }];
    };
    const info = await f.op.inspectProject();
    assert.equal(info.on_grid, true);
    assert.equal(info.displayed_quote, 24);
    assert.equal(info.assets_count, 1);
    const waited = await f.op.waitForNewResult({ previousTitles: ['Existing Take 1'], timeoutMs: 2000, pollMs: 10 });
    assert.equal(waited.found, true);
    assert.equal(waited.added[0].title, 'New Render 2');
    assert.equal(f.data.submitted, 0);
  }));
  console.log(JSON.stringify({ passed: true, tests, evidence_class: 'offline-mocked-browser-adversarial', real_provider_calls: 0, real_credit_spend: 0 }));
})().catch(error => { console.error(error);process.exitCode = 1; });
