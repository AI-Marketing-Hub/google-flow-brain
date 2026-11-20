/* Load with Playwriter -f after setting state.flowBrainRoot. No browser action runs on load. */
const flowFs = require('node:fs');
const flowPath = require('node:path');
const flowCrypto = require('node:crypto');
const flowDigest = value => flowCrypto.createHash('sha256').update(value).digest('hex');
const flowNormalize = value => value.replace(/\s+/g, ' ').trim();
const flowRoot = flowPath.resolve(state.flowBrainRoot || '.');
if (!flowFs.existsSync(flowPath.join(flowRoot, 'references/catalog.json'))) throw new Error('Set state.flowBrainRoot to the canonical pack before loading');

state.flowOps = {
  version: 1,
  capabilities: ['cdn-download', 'native-blob-download', 'project-runtime-override', 'inspect-project', 'list-assets', 'wait-for-result'],
  forPage(ctx) {
    for (const key of ['page', 'snapshot', 'getLatestLogs', 'emit']) if (!ctx[key]) throw new Error('A fresh per-call browser context needs ' + key);
    const page = ctx.page;
    const project = ctx.projectDir ? flowFs.realpathSync(ctx.projectDir) : null;
    const json = file => JSON.parse(flowFs.readFileSync(file, 'utf8'));
    const projectFile = (relative, write = false) => {
      if (!project) throw new Error('projectDir is required for private files');
      const path = flowPath.resolve(project, relative);
      if (path === project || !path.startsWith(project + flowPath.sep)) throw new Error('Project path escapes its boundary');
      let existing = path;
      while (!flowFs.existsSync(existing)) existing = flowPath.dirname(existing);
      if (!flowFs.realpathSync(existing).startsWith(project + flowPath.sep) && flowFs.realpathSync(existing) !== project) throw new Error('Symlink escapes project');
      if (!write && !flowFs.statSync(path).isFile()) throw new Error('Expected a project file');
      return path;
    };
    const runtime = () => {
      if (ctx.runtimeOverrideFile) {
        const override = json(projectFile(ctx.runtimeOverrideFile));
        if (override.version !== 1 || override.synthetic === true || typeof override.authorized_by !== 'string' || !override.authorized_by.trim()) {
          throw new Error('Project runtime override is malformed or synthetic');
        }
        if (typeof override.live_input_enabled !== 'boolean' || typeof override.live_dispatch_enabled !== 'boolean') {
          throw new Error('Project runtime override requires explicit boolean gates');
        }
        if (!ctx.projectUrl || typeof override.project_url !== 'string' || override.project_url.replace(/\/$/, '') !== ctx.projectUrl.replace(/\/$/, '')) {
          throw new Error('Project runtime override belongs to a different project URL');
        }
        return override;
      }
      const file = flowPath.join(flowRoot, 'references/operator/runtime-status.json');
      return flowFs.existsSync(file) ? json(file) : { live_input_enabled: false, live_dispatch_enabled: false };
    };
    const requireLiveDispatch = () => { if (runtime().live_dispatch_enabled !== true) throw new Error('Live dispatch is blocked by runtime status'); };
    const requireLiveInput = () => { if (runtime().live_input_enabled !== true) throw new Error('Live input is blocked by the retained runtime incident; do not bypass it'); };
    const bytes = file => flowFs.readFileSync(projectFile(file));
    const hashedFile = (file, digest) => {
      if (!/^[a-f0-9]{64}$/.test(digest || '')) throw new Error('Expected a SHA256 digest');
      const value = bytes(file);
      if (flowDigest(value) !== digest) throw new Error('File hash changed: ' + file);
      return value;
    };
    const requireGrid = () => {
      const url = new URL(page.url());
      if (url.origin !== 'https://flow.google.com' || !/^\/project\/[a-f0-9-]+\/?$/.test(url.pathname)) throw new Error('This action requires the project grid, not an editor or Tool');
      if (ctx.projectUrl && url.href.replace(/\/$/, '') !== ctx.projectUrl.replace(/\/$/, '')) throw new Error('Wrong project');
    };
    const one = async (role, name) => {
      const loc = page.getByRole(role, { name, exact: typeof name === 'string' });
      if (await loc.count() !== 1) throw new Error('Control is missing or ambiguous: ' + role + ' / ' + name);
      return loc;
    };
    const observe = async label => {
      let text;
      // A read may be repeated when navigation invalidates its snapshot. Never repeat the action.
      for (let n = 0; n < 2; n++) {
        try { text = await ctx.snapshot({ page, showDiffSinceLastCall: false }); break; }
        catch (error) { if (n || !/navigated|detached/i.test(error.message)) throw error; }
      }
      text = text.replace(/(role=button\[name="Close account panel"[^\n]*\n)[\s\S]*?(\s*- role=link\[name="Switch account")/g, '$1 [account identity omitted]\n$2');
      text = text.replace(/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g, '[email omitted]');
      const result = { step: label, url: page.url(), snapshot: text, logs: await ctx.getLatestLogs({ page }) };
      ctx.emit(result);
      return result;
    };
    const click = async (role, name, label) => { await (await one(role, name)).click(); await observe(label || String(name)); };
    const inputClick = async (role, name) => { requireLiveInput(); const control = await one(role, name); requireLiveInput(); await control.click(); await observe(String(name)); };
    const press = async (loc, key) => { requireLiveInput(); await loc.press(key); await observe('key ' + key); };
    const quote = async () => {
      const text = await (await one('link', /^\d[\d,]* credits$/)).innerText();
      const match = text.match(/^(\d[\d,]*) credits$/);
      if (!match) throw new Error('Unknown quote');
      return Number(match[1].replace(/,/g, ''));
    };
    const settings = async () => {
      requireGrid();
      if (!await page.getByRole('radio', { name: 'Video', exact: true }).count()) await click('button', 'Settings trigger');
    };
    const resolutionLabel = value => value === '360p' ? '360p 360p generates faster at lower resolution' : value;
    const checked = async (name) => (await one('radio', name)).isChecked();
    const numericAttribute = async (loc, aria, native) => {
      const value = await loc.getAttribute(aria) ?? await loc.getAttribute(native);
      return value === null ? NaN : Number(value);
    };
    const sliderState = async loc => loc.evaluate(element => {
      const native = Number(element.getAttribute('aria-valuenow') ?? element.value);
      const min = Number(element.getAttribute('aria-valuemin') ?? element.getAttribute('min'));
      const max = Number(element.getAttribute('aria-valuemax') ?? element.getAttribute('max'));
      let display = null;
      for (let parent = element.parentElement, n = 0; parent && n < 5; parent = parent.parentElement, n++) {
        const match = (parent.textContent || '').trim().match(/^Length\s*(\d+)\s*Sec$/i);
        if (match) { display = Number(match[1]); break; }
      }
      const value = display ?? (min === 0 && max === 12 ? NaN : native);
      return { value, native, min, max, step: Number(element.getAttribute('step') ?? 1) };
    });
    const sliderValue = async loc => (await sliderState(loc)).value;
    const readProfile = async expected => {
      await settings();
      for (const name of [expected.media, expected.type, expected.aspect, resolutionLabel(expected.resolution), expected.thinking, 'x' + expected.outputs].filter(Boolean)) {
        if (!await checked(name)) throw new Error('Selected setting differs: ' + name);
      }
      if (!(await (await one('button', 'Select model family')).innerText()).includes(expected.modelLabel)) throw new Error('Model differs');
      if (expected.media === 'Video') {
        const length = await one('slider', 'Length');
        const value = await sliderValue(length);
        if (value !== expected.duration) throw new Error('Duration differs or cannot be read');
      }
      return { profile: expected, quote: await quote() };
    };
    const inspectDraft = async (value, generateHandle) => {
      await settings();
      const handle = async (role, name) => (await one(role, name)).elementHandle();
      const names = [value.expected.media, value.expected.type, value.expected.aspect, resolutionLabel(value.expected.resolution), 'x' + value.expected.outputs];
      const nodes = { prompt: await handle('textbox', 'What do you want to create?'),
        radios: [], model: await handle('button', 'Select model family'), length: await handle('slider', 'Length'),
        quote: await handle('link', /^\d[\d,]* credits$/), generate: generateHandle || await handle('button', 'Start generation'), images: [] };
      for (const name of names) nodes.radios.push(await handle('radio', name));
      const images = page.getByRole('img', { name: 'Ingredient image', exact: true });
      if (await images.count() !== value.shot.references.length) throw new Error('Reference count differs');
      for (let n = 0; n < value.shot.references.length; n++) nodes.images.push(await images.nth(n).elementHandle());
      // One synchronous DOM read prevents UI events interleaving between individual field reads.
      const current = await page.evaluate(elements => {
        const all = [elements.prompt, elements.model, elements.length, elements.quote, elements.generate, ...elements.radios, ...elements.images];
        if (all.some(element => !element || !element.isConnected)) throw new Error('Draft controls detached during validation');
        let duration = Number(elements.length.getAttribute('aria-valuenow') ?? elements.length.value);
        let display = null;
        for (let parent = elements.length.parentElement, n = 0; parent && n < 5; parent = parent.parentElement, n++) {
          const match = (parent.textContent || '').trim().match(/^Length\s*(\d+)\s*Sec$/i);
          if (match) { display = Number(match[1]); break; }
        }
        if (display !== null) duration = display;
        else if (Number(elements.length.getAttribute('aria-valuemin') ?? elements.length.getAttribute('min')) === 0 && Number(elements.length.getAttribute('aria-valuemax') ?? elements.length.getAttribute('max')) === 12) duration = NaN;
        return { prompt: elements.prompt.innerText,
          checked: elements.radios.map(element => element.getAttribute('aria-checked') === 'true' || element.checked === true),
          model: elements.model.textContent, duration,
          quote: elements.quote.textContent.trim(), images: Array.from(elements.prompt.ownerDocument.querySelectorAll('img[alt="Ingredient image"], [role="img"][aria-label="Ingredient image"]')).map(element => element.getAttribute('src')),
          disabled: elements.generate.disabled === true || elements.generate.getAttribute('aria-disabled') === 'true' };
      }, nodes);
      if (flowNormalize(current.prompt) !== flowNormalize(value.prompt)) throw new Error('Draft prompt differs from approved file');
      if (current.checked.some(checked => !checked)) throw new Error('Selected setting differs');
      if (!current.model.includes(value.expected.modelLabel)) throw new Error('Model differs');
      if (current.duration !== value.expected.duration) throw new Error('Duration differs or cannot be read');
      if (current.disabled) throw new Error('Start generation is disabled');
      const match = current.quote.match(/^(\d[\d,]*) credits$/);
      if (!match || Number(match[1].replace(/,/g, '')) !== value.shot.quoted_credits) throw new Error('Displayed quote changed');
      if (current.images.length !== value.shot.references.length) throw new Error('Reference count differs');
      const parseRefId = src => {
        const url = new URL(src);
        if (url.origin === 'https://flow-content.google' && /^\/image\/[a-f0-9-]+$/.test(url.pathname)) return url.pathname.split('/').pop();
        if (url.origin === 'https://flow.google.com' && /^\/asb\/[A-Za-z0-9_-]+(?:=[A-Za-z0-9_-]+)?$/.test(url.pathname)) return url.pathname.split('/').pop().split('=')[0];
        throw new Error('Unrecognized image reference');
      };
      const nativeIds = current.images.map(parseRefId);
      if (new Set(nativeIds).size !== value.shot.references.length || nativeIds.sort().join() !== value.shot.references.map(reference => reference.native_media_id).sort().join()) throw new Error('Attached native image identity differs');
      return { quote: Number(match[1].replace(/,/g, '')) };
    };
    const assertReferences = async refs => {
      const images = page.getByRole('img', { name: 'Ingredient image', exact: true });
      if (await images.count() !== refs.length) throw new Error('Reference count differs');
      const actual = [];
      for (let n = 0; n < refs.length; n++) {
        const src = await images.nth(n).getAttribute('src');
        const url = new URL(src);
        if (url.origin === 'https://flow-content.google' && /^\/image\/[a-f0-9-]+$/.test(url.pathname)) actual.push(url.pathname.split('/').pop());
        else if (url.origin === 'https://flow.google.com' && /^\/asb\/[A-Za-z0-9_-]+(?:=[A-Za-z0-9_-]+)?$/.test(url.pathname)) actual.push(url.pathname.split('/').pop().split('=')[0]);
        else throw new Error('Unrecognized image reference');
      }
      for (const ref of refs) hashedFile(ref.file, ref.sha256);
      if (new Set(actual).size !== refs.length || actual.sort().join() !== refs.map(r => r.native_media_id).sort().join()) throw new Error('Attached native image identity differs');
    };
    const ledgerPath = () => projectFile('submissions.jsonl', true);
    const ledger = () => flowFs.existsSync(ledgerPath()) ? flowFs.readFileSync(ledgerPath(), 'utf8').split('\n').filter(Boolean).map(x => JSON.parse(x)) : [];
    const append = row => flowFs.appendFileSync(ledgerPath(), JSON.stringify({ version: 2, at: new Date().toISOString(), ...row }) + '\n');
    const takeKey = row => flowDigest(row.approval + '\n' + row.shot + '\n' + row.take);
    const checkedLedger = () => {
      const rows = ledger();
      const reconciled = new Map();
      for (const row of rows.filter(r => r.event === 'submission-reconciled')) {
        if (row.billing_known !== true || !Number.isFinite(row.actual_credits) || row.actual_credits < 0 || !['completed', 'failed'].includes(row.outcome) || !row.recorded_by?.trim()) throw new Error('Reconciliation evidence or known billing is missing');
        if (row.outcome === 'completed' && !/^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$/.test(row.native_media_id || '')) throw new Error('Reconciliation lacks native result identity');
        hashedFile(row.evidence_file, row.evidence_sha256);
        hashedFile('.operator-locks/' + takeKey(row) + '.json', row.dispatch_marker_sha256);
        if (reconciled.has(takeKey(row))) throw new Error('Duplicate reconciliation record');
        reconciled.set(takeKey(row), row);
      }
      return { rows, reconciled };
    };
    const loadApproval = (approvalFile, shotId) => {
      const approval = json(projectFile(approvalFile));
      const status = json(projectFile('project.json'));
      if (typeof approval.id !== 'string' || !approval.id.trim()) throw new Error('Explicit current approval is missing');
      if (approval.version !== 1 || approval.synthetic || approval.status !== 'approved' || approval.authority !== 'explicit-user' || !approval.user_message?.trim()) throw new Error('Explicit current approval is missing');
      const history = checkedLedger();
      const requested = approval.shots?.find(s => s.id === shotId);
      if (requested && history.rows.some(r => r.event === 'submit-click-started' && r.approval === approval.id && r.shot === shotId && r.take === requested.take)) throw new Error('This approved take was already attempted; reconcile it');
      if (status.generation_authorized !== true || status.approval_consumed !== false || status.reconciliation_required !== false) throw new Error('Project approval is absent, consumed, or needs reconciliation');
      if (approval.project_url !== page.url().replace(/\/$/, '')) throw new Error('Approval belongs to a different project');
      if (approval.retry_limit !== 0) throw new Error('This helper supports one attempt per approved take');
      const plan = JSON.parse(hashedFile(approval.plan_file, approval.plan_file_sha256).toString('utf8'));
      const preflight = JSON.parse(hashedFile(approval.preflight_file, approval.preflight_file_sha256).toString('utf8'));
      if (preflight.valid !== true || preflight.plan_sha256 !== approval.plan_semantic_sha256) throw new Error('Preflight is not bound to this approval');
      const matches = approval.shots.filter(s => s.id === shotId);
      if (matches.length !== 1) throw new Error('Shot is absent or ambiguous in approval');
      const shot = matches[0];
      if (typeof shot.take !== 'string' || !shot.take.trim()) throw new Error('Approved take identity is missing');
      const planned = plan.shots.filter(s => s.id === shotId);
      if (planned.length !== 1) throw new Error('Shot is absent or ambiguous in plan');
      const item = planned[0];
      const model = item.model || plan.profile.model;
      if (item.mode !== 'references' || model !== 'omni-flash-1.2' || shot.references.length !== 1) throw new Error('Paid helper supports the observed Omni 1.2 single-image Ingredients path only');
      const expected = { media: 'Video', type: 'Ingredients', modelLabel: 'Omni 1.2 Flash', aspect: plan.profile.aspect, resolution: plan.profile.resolution, duration: item.duration, outputs: item.outputs || 1 };
      if (Object.keys(expected).length !== Object.keys(shot.profile).length || Object.entries(expected).some(([key, value]) => shot.profile[key] !== value)) throw new Error('Approval profile differs from the plan');
      const prompt = hashedFile(shot.prompt_file, shot.prompt_sha256).toString('utf8');
      if (flowNormalize(prompt) !== flowNormalize(item.prompt + '\n\nSound: ' + item.audio)) throw new Error('Copy prompt differs from the typed plan');
      const boundAssets = item.references.map(id => plan.assets[id]);
      if (boundAssets.length !== 1 || boundAssets[0].sha256 !== shot.references[0].sha256 || boundAssets[0].file !== shot.references[0].file) throw new Error('Reference differs from the plan');
      for (const reference of shot.references) hashedFile(reference.file, reference.sha256);
      if (!Number.isFinite(approval.max_credits) || approval.max_credits < 0 || !Number.isFinite(shot.quoted_credits) || shot.quoted_credits < 0) throw new Error('Credit limit is unknown');
      const starts = history.rows.filter(r => r.event === 'submit-click-started');
      if (starts.some(r => !Number.isFinite(r.quote_credits))) throw new Error('Existing charge reservation is unknown');
      const events = starts.filter(r => r.approval === approval.id);
      if (events.reduce((sum, row) => sum + (history.reconciled.get(takeKey(row))?.actual_credits ?? row.quote_credits), 0) + shot.quoted_credits > approval.max_credits) throw new Error('Approval budget exceeded');
      if (history.rows.some(row => ['submit-click-started', 'submit-click-returned', 'submission-uncertain'].includes(row.event) && !history.reconciled.has(takeKey(row)))) throw new Error('Project has an unresolved submission; reconcile it before another attempt');
      const markerDir = projectFile('.operator-locks', true);
      if (flowFs.existsSync(markerDir)) {
        for (const name of flowFs.readdirSync(markerDir).filter(name => name.endsWith('.json'))) {
          const marker = json(projectFile('.operator-locks/' + name));
          if (name !== takeKey(marker) + '.json' || !history.reconciled.has(takeKey(marker))) throw new Error('Project has an unresolved dispatch marker; reconcile it before another attempt');
        }
      }
      return { approval, shot, prompt, expected };
    };
    return {
      observe,
      async openAsset({ title }) {
        requireGrid();
        await (await one('group', title)).click();
        await page.getByRole('heading', { name: title, exact: true }).waitFor({ state: 'visible' });
        await one('heading', title);
        await observe('open existing asset');
        const url = new URL(page.url());
        if (url.origin !== 'https://flow.google.com' || !/\/edit\/[a-f0-9-]+$/.test(url.pathname)) throw new Error('Unexpected asset editor route');
        return { editor_asset_id: url.pathname.split('/').pop(), title };
      },
      async fillPrompt({ file, sha256, execute = false }) {
        const text = hashedFile(file, sha256).toString('utf8');
        if (execute !== true) return { file_verified: true, prompt_sha256: sha256, bytes: Buffer.byteLength(text), dry_run: true, entry_verified: false, execution_enabled: false };
        requireLiveInput(); requireGrid();
        if (page.keyboard && await page.getByRole('radio', { name: 'Video', exact: true }).count()) {
          await page.keyboard.press('Escape');
        }
        const box = await one('textbox', 'What do you want to create?');
        if (flowNormalize(await box.innerText()) === flowNormalize(text)) {
          await observe('existing prompt verified');
          return { prompt_sha256: sha256, verified: true, already_present: true };
        }
        await box.click(); await observe('focus prompt');
        requireLiveInput();
        if (page.keyboard && typeof page.keyboard.insertText === 'function') {
          await page.keyboard.press('Control+a');
          await page.keyboard.press('Backspace');
          await page.keyboard.insertText(text.trim());
        } else {
          await box.fill(text);
        }
        await observe('fill prompt');
        if (flowNormalize(await box.innerText()) !== flowNormalize(text)) throw new Error('Prompt entry did not round-trip');
        return { prompt_sha256: sha256, verified: true };
      },
      async attachImage({ optionName, reference, execute = false }) {
        hashedFile(reference.file, reference.sha256);
        if (execute !== true) return { file_verified: true, native_media_id: reference.native_media_id, dry_run: true, execution_enabled: false };
        requireLiveInput(); requireGrid();
        const current = await page.getByRole('img', { name: 'Ingredient image', exact: true }).count();
        if (current) { await assertReferences([reference]); return { already_attached: true }; }
        await inputClick('button', 'Add ingredients to the prompt box');
        await page.getByRole('option', { name: optionName, exact: true }).waitFor({ state: 'visible' });
        await inputClick('option', optionName);
        if (!await page.getByRole('img', { name: 'Ingredient image', exact: true }).count() && await page.getByRole('button', { name: 'Add to prompt', exact: true }).count()) {
          await inputClick('button', 'Add to prompt');
        }
        await page.getByRole('img', { name: 'Ingredient image', exact: true }).waitFor({ state: 'visible' });
        await assertReferences([reference]);
        return { attached: true, native_media_id: reference.native_media_id };
      },
      async setProfile(profile, { execute = false } = {}) {
        if (!['Image', 'Video'].includes(profile.media) || !Number.isInteger(profile.outputs) || profile.outputs < 1 || profile.outputs > 4) throw new Error('Incomplete profile');
        if (profile.media === 'Video' && (!profile.type || !profile.resolution || !Number.isInteger(profile.duration))) throw new Error('Video profile needs type, resolution, and duration');
        if (profile.media === 'Image' && !profile.thinking) throw new Error('Image profile needs its observed thinking level');
        if (execute !== true) return { profile, dry_run: true, execution_enabled: false };
        requireLiveInput(); requireGrid();
        await settings();
        for (const name of [profile.media, profile.type, profile.aspect, resolutionLabel(profile.resolution), profile.thinking, 'x' + profile.outputs].filter(Boolean)) {
          if (!await checked(name)) await inputClick('radio', name);
        }
        const model = await one('button', 'Select model family');
        if (!(await model.innerText()).includes(profile.modelLabel)) { requireLiveInput(); await model.click(); await observe('open model menu'); await inputClick('menuitem', profile.modelLabel); }
        if (profile.media === 'Video') {
          const slider = await one('slider', 'Length');
          const state = await sliderState(slider);
          const now = state.value;
          if (!Number.isFinite(now)) throw new Error('Unreadable duration value');
          if (profile.duration !== now) {
            const offset = now - state.native;
            const min = state.min + offset;
            const max = state.max + offset;
            const step = state.step;
            const steps = Math.abs(profile.duration - now) / step;
            if (![min, max, step].every(Number.isFinite) || step <= 0 || profile.duration < min || profile.duration > max || !Number.isInteger(steps) || steps > 100) throw new Error('Unsupported or unreadable duration range');
            for (let n = 0; n < steps; n++) await press(slider, profile.duration > now ? 'ArrowRight' : 'ArrowLeft');
          }
        }
        return readProfile(profile);
      },
      readProfile,
      async prepareSubmission({ approvalFile, shotId }) {
        requireGrid();
        const value = loadApproval(approvalFile, shotId);
        await observe('validate preparation');
        const checkedProfile = await inspectDraft(value);
        return { valid: true, dry_run: true, execution_enabled: false, approval: value.approval.id, shot: shotId, quote: checkedProfile.quote };
      },
      async submitOnce({ approvalFile, shotId, execute = false }) {
        if (execute === true) requireLiveDispatch();
        const approvalDigest = flowDigest(bytes(approvalFile));
        const unchangedApproval = () => { if (flowDigest(bytes(approvalFile)) !== approvalDigest) throw new Error('Approval changed during preparation'); };
        const proof = await this.prepareSubmission({ approvalFile, shotId });
        if (execute !== true) return proof;
        unchangedApproval(); requireLiveDispatch();
        const start = await (await one('button', 'Start generation')).elementHandle();
        await start.click({ trial: true, timeout: 5000 });
        // Keep the quoted settings observable. Refuse blocked actionability instead of dismissing the panel.
        const finalValue = loadApproval(approvalFile, shotId);
        const finalProof = await inspectDraft(finalValue, start);
        unchangedApproval(); requireLiveDispatch(); requireGrid();
        const directory = projectFile('.operator-locks', true);
        flowFs.mkdirSync(directory, { recursive: true });
        const reservation = flowPath.join(directory, 'project.reservation');
        flowFs.writeFileSync(reservation, JSON.stringify({ approval: proof.approval }), { flag: 'wx' });
        try {
          const value = loadApproval(approvalFile, shotId);
          unchangedApproval(); requireLiveDispatch(); requireGrid();
          const key = takeKey({ approval: value.approval.id, shot: shotId, take: value.shot.take });
          flowFs.writeFileSync(flowPath.join(directory, key + '.json'), JSON.stringify({ approval: value.approval.id, shot: shotId, take: value.shot.take, quote_credits: finalProof.quote }), { flag: 'wx' });
          append({ event: 'submit-click-started', approval: value.approval.id, shot: shotId, take: value.shot.take, quote_credits: finalProof.quote });
          const status = json(projectFile('project.json'));
          status.reconciliation_required = true;
          flowFs.writeFileSync(projectFile('project.json'), JSON.stringify(status, null, 2) + '\n');
          try { await start.click({ timeout: 5000 }); await observe('submission returned; inspect history'); }
          catch (error) { append({ event: 'submission-uncertain', approval: value.approval.id, shot: shotId, take: value.shot.take }); throw error; }
          append({ event: 'submit-click-returned', approval: value.approval.id, shot: shotId, take: value.shot.take, outcome: 'not-yet-reconciled' });
          return { submitted_once: true, outcome: 'inspect history and reconcile billing', approval: value.approval.id, shot: shotId };
        } finally { flowFs.unlinkSync(reservation); }
      },
      async listAssets({ limit = 50 } = {}) {
        requireGrid();
        const cap = Math.max(1, Math.min(200, Number(limit) || 50));
        const items = await page.evaluate(maxItems => {
          const cards = Array.from(document.querySelectorAll('[role="group"]'));
          const seen = new Set();
          const out = [];
          for (const card of cards) {
            const label = (card.getAttribute('aria-label') || card.textContent || '').replace(/\s+/g, ' ').trim();
            if (!label || seen.has(label)) continue;
            const hasVideo = Boolean(card.querySelector('video') || /\bvideo\b|\b\d+:\d+\b/i.test(label));
            const hasImage = Boolean(card.querySelector('img'));
            if (!hasVideo && !hasImage) continue;
            seen.add(label);
            out.push({ title: label, media_type: hasVideo ? 'video' : 'image', has_video: hasVideo, has_image: hasImage });
            if (out.length >= maxItems) break;
          }
          return out;
        }, cap);
        return { url: page.url(), count: items.length, items };
      },
      async inspectProject({ limit = 50 } = {}) {
        const observation = await observe('inspect project');
        const url = new URL(page.url());
        const onGrid = url.origin === 'https://flow.google.com' && /^\/project\/[a-f0-9-]+\/?$/.test(url.pathname);
        const assets = onGrid ? await this.listAssets({ limit }) : { url: page.url(), count: 0, items: [] };
        let displayedQuote = null;
        try {
          const quoteLoc = page.getByRole('link', { name: /^\d[\d,]* credits$/ });
          if (await quoteLoc.count() === 1) {
            const m = (await quoteLoc.innerText()).match(/^(\d[\d,]*) credits$/);
            if (m) displayedQuote = Number(m[1].replace(/,/g, ''));
          }
        } catch {}
        const gate = runtime();
        return {
          url: page.url(),
          on_grid: onGrid,
          runtime_gate: { live_input_enabled: gate.live_input_enabled === true, live_dispatch_enabled: gate.live_dispatch_enabled === true, override_active: Boolean(ctx.runtimeOverrideFile) },
          displayed_quote: displayedQuote,
          assets_count: assets.count,
          assets: assets.items,
          observation_step: observation.step
        };
      },
      async waitForNewResult({ previousTitles = [], timeoutMs = 180000, pollMs = 5000 } = {}) {
        requireGrid();
        const baseline = new Set(previousTitles);
        const deadline = Date.now() + Math.max(1000, Number(timeoutMs) || 180000);
        const interval = Math.max(250, Number(pollMs) || 5000);
        while (Date.now() <= deadline) {
          if (ctx.signal?.aborted) throw new Error('Wait aborted');
          const listing = await this.listAssets({ limit: 100 });
          const added = listing.items.filter(item => !baseline.has(item.title));
          if (added.length > 0) {
            await observe('new grid result observed');
            return { found: true, added, total_assets: listing.count };
          }
          if (Date.now() + interval > deadline) break;
          await new Promise(resolve => setTimeout(resolve, interval));
        }
        return { found: false, added: [], timed_out: true };
      },
      async downloadOriginal({ editorAssetId, destination, expectedSha256, expectedMediaId, mode = 'auto' }) {
        const target = projectFile(destination, true);
        if (flowFs.existsSync(target)) {
          const hash = flowDigest(flowFs.readFileSync(target));
          if (expectedSha256 && hash === expectedSha256) return { file: destination, sha256: hash, already_present: true };
          throw new Error('Destination already exists without a matching expected hash');
        }
        if ((!expectedSha256 || !/^[a-f0-9]{64}$/.test(expectedSha256)) && (!expectedMediaId || !/^[a-f0-9-]+$/.test(expectedMediaId))) throw new Error('Expected media identity is required before download');
        const wanted = new URL(ctx.projectUrl.replace(/\/$/, ''));
        wanted.pathname += '/edit/' + editorAssetId;
        if (page.url().split('?')[0] !== wanted.href) throw new Error('Wrong editor asset');
        const candidates = [];
        const handler = response => { const url = new URL(response.url()); if (url.origin === 'https://flow-content.google' && /^\/video\/[a-f0-9-]+$/.test(url.pathname) && response.status() === 200) candidates.push(response.url()); };
        const canHookBlob = mode !== 'cdn' && typeof page.waitForEvent === 'function' && typeof page.evaluate === 'function';
        let blobHookInstalled = false;
        page.on('response', handler);
        try {
          if (canHookBlob) {
            await page.evaluate(() => {
              if (!window.__flowBlobCapture) {
                const orig = URL.createObjectURL;
                const blobs = new Map();
                window.__flowBlobCapture = { orig, blobs };
                URL.createObjectURL = function(obj) {
                  const created = orig.call(URL, obj);
                  if (typeof created === 'string' && created.startsWith('blob:') && obj instanceof Blob) blobs.set(created, obj);
                  return created;
                };
              }
            });
            blobHookInstalled = true;
          }
          await click('button', 'Download media');
          if (page.url().split('?')[0] !== wanted.href) throw new Error('Editor changed');
          const waits = [];
          if (mode !== 'blob' && typeof page.waitForResponse === 'function') {
            waits.push(page.waitForResponse(r => r.url().startsWith('https://flow-content.google/video/') && r.status() === 200, { timeout: 15000 }).then(value => ({ kind: 'cdn', value }), error => ({ kind: 'cdn', error })));
          }
          if (canHookBlob) {
            waits.push(page.waitForEvent('download', { timeout: 15000 }).then(value => ({ kind: 'blob', value }), error => ({ kind: 'blob', error })));
          }
          if (!waits.length) throw new Error('Page does not support response or download observation');
          await click('menuitem', '720p Original size');
          let winner = null;
          if (waits.length === 1) {
            winner = await waits[0];
          } else {
            winner = await new Promise((resolve, reject) => {
              let settled = false;
              let failures = 0;
              const errs = [];
              for (const p of waits) {
                p.then(res => {
                  if (settled) return;
                  if (!res.error) { settled = true; resolve(res); }
                  else { failures++; errs.push(res.error); if (failures === waits.length) reject(errs[0]); }
                });
              }
            });
          }
          if (winner.error) throw winner.error;
          if (page.url().split('?')[0] !== wanted.href) throw new Error('Editor changed');
          if (winner.kind === 'blob') {
            const download = winner.value;
            const blobUrl = typeof download.url === 'function' ? download.url() : '';
            if (!blobUrl || !blobUrl.startsWith('blob:')) throw new Error('Expected native blob download URL');
            if (expectedMediaId && expectedMediaId !== editorAssetId && !expectedSha256) throw new Error('Native blob download cannot prove a distinct CDN media ID without expectedSha256');
            const base64 = await page.evaluate(async targetUrl => {
              const store = window.__flowBlobCapture;
              if (!store || !store.blobs.has(targetUrl)) throw new Error('Matched blob object was not retained');
              const blob = store.blobs.get(targetUrl);
              return new Promise((resolve, reject) => {
                const reader = new FileReader();
                reader.onerror = () => reject(new Error('Blob FileReader failed'));
                reader.onload = () => {
                  const dataUrl = String(reader.result || '');
                  const idx = dataUrl.indexOf(',');
                  if (idx < 0) return reject(new Error('Invalid data URL from blob'));
                  resolve(dataUrl.slice(idx + 1));
                };
                reader.readAsDataURL(blob);
              });
            }, blobUrl);
            const buffer = Buffer.from(base64, 'base64');
            if (buffer.length < 12 || buffer.toString('ascii', 4, 8) !== 'ftyp') throw new Error('Downloaded content is not an MP4');
            const hash = flowDigest(buffer);
            if (expectedSha256 && hash !== expectedSha256) throw new Error('Original file identity differs');
            flowFs.mkdirSync(flowPath.dirname(target), { recursive: true });
            projectFile(destination, true);
            flowFs.writeFileSync(target, buffer, { flag: 'wx' });
            return {
              file: destination,
              bytes: buffer.length,
              sha256: hash,
              editor_asset_id: editorAssetId,
              media_id: editorAssetId,
              download_mode: 'native-blob',
              suggested_filename: typeof download.suggestedFilename === 'function' ? download.suggestedFilename() : null,
              signed_url_retained: false
            };
          }
          const paths = [...new Set(candidates.map(url => new URL(url).pathname))];
          if (paths.length !== 1 || page.url().split('?')[0] !== wanted.href) throw new Error('Media identity is ambiguous');
          if (expectedMediaId && paths[0] !== '/video/' + expectedMediaId) throw new Error('Original media identity differs');
          if (!ctx.fetch) throw new Error('Pass the current sandbox fetch and signal');
          const response = await ctx.fetch(candidates.find(url => new URL(url).pathname === paths[0]), { signal: ctx.signal });
          if (!response.ok) throw new Error('Original download HTTP ' + response.status);
          const buffer = Buffer.from(await response.arrayBuffer());
          if (buffer.toString('ascii', 4, 8) !== 'ftyp') throw new Error('Downloaded content is not an MP4');
          const hash = flowDigest(buffer);
          if (expectedSha256 && hash !== expectedSha256) throw new Error('Original file identity differs');
          flowFs.mkdirSync(flowPath.dirname(target), { recursive: true });
          projectFile(destination, true);
          flowFs.writeFileSync(target, buffer, { flag: 'wx' });
          return { file: destination, bytes: buffer.length, sha256: hash, editor_asset_id: editorAssetId, media_id: paths[0].split('/').pop(), download_mode: 'cdn', signed_url_retained: false };
        } finally {
          page.off('response', handler);
          if (blobHookInstalled) {
            try {
              await page.evaluate(() => {
                if (window.__flowBlobCapture) {
                  URL.createObjectURL = window.__flowBlobCapture.orig;
                  window.__flowBlobCapture.blobs.clear();
                  delete window.__flowBlobCapture;
                }
              });
            } catch {}
          }
        }
      }
    };
  }
};
