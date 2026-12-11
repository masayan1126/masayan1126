import { calculate, requiredViewsPerVideo, targetHours, watchVariationPercent } from './youtube-monetization-model.mjs';

const byId = id => document.getElementById(id);
const storageKey = 'studio.youtube-monetization.v1';
// Show the feedback long enough to read even when the calculation finishes immediately.
const calculationFeedbackMs = 800;
let calculating = false;
const format = (value, digits = 0) => Number.isFinite(value)
  ? value.toLocaleString('ja-JP', { maximumFractionDigits: digits }) : '—';

function node(tag, text, className) {
  const el = document.createElement(tag);
  if (text != null) el.textContent = text;
  if (className) el.className = className;
  return el;
}
let saved = {};
let storageOK = true;
try { saved = JSON.parse(localStorage.getItem(storageKey) || '{}') || {}; }
catch { storageOK = false; }
const fields = new Map();
function field(parent, {id, label, unit, min, required = false, placeholder}) {
  const wrap = node('div', null, 'field');
  wrap.id = id + 'Wrap';
  const caption = node('label', label);
  caption.htmlFor = id;
  const control = node('div', null, 'control');
  const el = node('input');
  el.type = 'number'; el.step = 'any'; el.inputMode = 'decimal';
  el.id = id; el.name = id; el.min = min; el.required = required;
  el.placeholder = placeholder;
  el.value = typeof saved[id] === 'string' ? saved[id] : '';
  const suffix = node('span', unit, 'unit');
  suffix.id = id + 'Unit';
  el.setAttribute('aria-describedby', suffix.id);
  control.append(el, suffix);
  wrap.append(caption, control);
  parent.append(wrap);
  fields.set(id, el);
}
const steps = [
  { id:'frequency', name:'1週間の投稿本数', title:'週に何本投稿しますか？',
    hint:'隔週で1本なら「0.5」と入力してください。',
    inputs:[{id:'posts',label:'週の投稿本数',unit:'本',min:0.1,required:true,placeholder:'例 5'}] },
  { id:'watch', name:'視聴時間', title:'1回の再生で、平均何分見てもらえそうですか？',
    hint:'3分30秒なら「3.5」と入力します。動画の長さが決まっていれば、視聴時間の上限にも使えます。',
    inputs:[{id:'avd',label:'平均視聴時間',unit:'分',min:0.01,required:true,placeholder:'例 3'},
            {id:'length',label:'動画の長さ（任意）',unit:'分',min:0.01,placeholder:'例 10'}] },
  { id:'baseline', name:'再生目標', title:'横動画1本に必要な再生回数', hint:'', inputs:[] },
  { id:'confirm', name:'入力内容の確認', title:'入力内容の確認',
    hint:'', inputs:[] }
];
const confirmation = steps[steps.length - 1];
for (const step of steps) {
  if (!step.inputs.length) continue;
  const panel = node('div',null,'question-fields');
  panel.id = step.id + 'Panel'; panel.hidden = true;
  for (const input of step.inputs) field(panel, input);
  byId('panels').append(panel);
}
const firstIncomplete = steps.find(step => step.inputs.some(input => !fields.get(input.id).validity.valid));
let current = steps.find(step => step.id === saved.wizardStep) ?? steps[0];
if (firstIncomplete && steps.indexOf(firstIncomplete) < steps.indexOf(current)) current = firstIncomplete;
let editingReview = false;

function numeric(id) {
  const number = fields.get(id).valueAsNumber;
  return Number.isFinite(number) ? number : null;
}
function persist() {
  const state = Object.fromEntries([...fields].map(([id, el]) => [id, el.value]));
  try { localStorage.setItem(storageKey, JSON.stringify({...state, wizardStep:current.id})); storageOK = true; }
  catch { storageOK = false; }
}
function validate(step) {
  for (const {id} of step.inputs) {
    const el = fields.get(id);
    el.setCustomValidity('');
    const value = numeric(id);
    if (value != null && value > Number.MAX_SAFE_INTEGER / (365 * 1.2 * targetHours)) {
      el.setCustomValidity('数値が大きすぎます。入力内容を確認してください。');
    }
    if (id === 'length' && numeric('length') != null && numeric('avd') > numeric('length')) {
      el.setCustomValidity('動画の長さは、平均視聴時間以上にしてください。');
    }
    if (el.validity.valid) continue;
    let message = '数値を確認してください。';
    if (el.validity.customError) message = el.validationMessage;
    else if (el.validity.valueMissing) message = 'この項目を入力してください。';
    else if (el.validity.rangeUnderflow) message = el.min + '以上の数値を入力してください。';
    if (step !== current) showStep(step);
    const error = node('small', message, 'error');
    error.id = id + 'Error';
    el.setAttribute('aria-invalid','true');
    el.setAttribute('aria-describedby', id + 'Unit ' + error.id);
    byId(id + 'Wrap').append(error);
    el.focus(); el.scrollIntoView({block:'center'});
    return false;
  }
  return true;
}
function clearErrors() {
  document.querySelectorAll('.field .error').forEach(el => el.remove());
  for (const el of fields.values()) {
    el.removeAttribute('aria-invalid');
    el.setAttribute('aria-describedby', el.id + 'Unit');
    el.setCustomValidity('');
  }
}
function calculationInputs(kind) {
  return {kind, posts: numeric('posts'), avd: numeric('avd'), length: numeric('length')};
}
function renderBaseline({posts, watch, views, annualViews}) {
  byId('baselineValue').textContent = format(views);
  byId('baselineMath').textContent = `1回あたり平均${format(watch,5)}分視聴される場合、${format(targetHours)}時間には、365日間で計${format(annualViews)}回の再生が必要です。週${format(posts,3)}本の投稿に振り分け、1本あたりの目標を切り上げました。`;
}
let reportText = '';
function renderResults({avd, posts, length, views, start, scenarios}) {
  const table = byId('forecast');
  table.replaceChildren();
  const header = table.createTHead().insertRow();
  for (const s of scenarios) {
    const th = node('th',s.label,s.style);
    th.scope = 'col'; th.id = 'case-' + s.style; header.append(th);
  }
  const body = table.createTBody(), dates = body.insertRow();
  dates.className = 'dates';
  for (const s of scenarios) {
    const cell = dates.insertCell();
    cell.setAttribute('headers','case-' + s.style);
    if (s.month) {
      cell.append(node('span',s.month.getUTCFullYear()+'年','year'),
        node('strong',s.month.getUTCMonth()+1+'月','month'),
        node('small',s.day+'日目','elapsed'));
    } else {
      cell.append(node('strong','未達','unmet'));
    }
  }
  const rows = [
    {id:'hours',title:'365日間の再生時間',unit:'時間',read:s=>Math.floor(s.hours)},
    {id:'minimum',title:'8,000時間に必要な再生回数（1本あたり）',unit:'回',read:s=>s.minViews}
  ];
  for (const row of rows) {
    const th = node('th',row.title);
    th.id = 'row-' + row.id; th.colSpan = scenarios.length;
    const titleRow = body.insertRow(); titleRow.className = 'row-title'; titleRow.append(th);
    const values = body.insertRow(); values.className = 'values ' + row.id + '-values';
    for (const s of scenarios) {
      const td = values.insertCell();
      td.setAttribute('headers','case-' + s.style + ' ' + th.id);
      td.append(node('b',format(row.read(s))),node('span',row.unit,'unit'));
    }
  }
  const premise = `週${format(posts,3)}本の投稿を続け、1本平均${format(views)}回の再生を1年間維持できた場合`;
  byId('pacePremise').textContent = premise;
  const shortfall = scenarios.find(s=>s.style === 'base' && !s.month) ?? scenarios.find(s=>!s.month);
  const explanation = byId('shortfall');
  explanation.hidden = !shortfall;
  explanation.textContent = shortfall
    ? `365日を過ぎた再生時間は集計から外れます。「${shortfall.label}」で達成するには、1本あたりあと${format(shortfall.minViews - views)}回の再生が必要です。`
    : '';
  const today = new Date(start);
  const startLabel = `${today.getUTCFullYear()}年${today.getUTCMonth()+1}月${today.getUTCDate()}日`;
  const timing = `今日（${startLabel}）からこのペースで再生された場合の目安です。目標の再生ペースに乗るまでの期間は含みません。`;
  byId('paceStart').textContent = timing;
  let basis = `この投稿ペースと再生回数では、365日間に約${format(posts * views * 365 / 7)}回再生。有効な再生時間を0時間から積み上げ、日割りで計算します。ショート動画の視聴は含みません。`;
  if (scenarios.some(s=>s.beforeRuleStart)) basis += '基準の適用前に8,000時間に届く場合は、申請時期を2027年2月と表示します。';
  let watchNote = `平均視聴${format(avd,5)}分を基準に、楽観的は${watchVariationPercent}％長く、悲観的は${watchVariationPercent}％短く計算します。`;
  if (length != null) watchNote += `上限は動画の長さ（${format(length,5)}分）です。`;
  byId('resultBasis').textContent = basis;
  byId('watchNote').textContent = watchNote;
  reportText = [byId('resultTitle').textContent,premise,timing,byId('eligibility').textContent,
    ...scenarios.map(s=>{
      const when = s.month ? s.month.getUTCFullYear()+'年'+(s.month.getUTCMonth()+1)+'月ごろ（'+s.day+'日目）' : '未達';
      return `${s.label}　${when}／365日で${format(Math.floor(s.hours))}時間／目標には1本${format(s.minViews)}回以上`;
    }),...(shortfall ? [byId('shortfall').textContent] : []),basis,watchNote].join('\n');
}
function renderReview() {
  const review = byId('review');
  review.replaceChildren();
  for (const step of steps) {
    if (!step.inputs.length) continue;
    const row = node('div',null,'review-row');
    const group = node('dd');
    row.append(node('dt',step.name));
    for (const {id,unit} of step.inputs) {
      const value = fields.get(id).value;
      if (id === 'length' && !value) continue;
      const prefix = id === 'length' ? '動画の長さ ' : id === 'avd' ? '平均 ' : '';
      group.append(node('p',prefix + value + unit));
    }
    const edit = node('button','修正','edit');
    edit.type = 'button'; edit.setAttribute('aria-label',step.name + 'を修正');
    edit.addEventListener('click',()=>{ editingReview = true; showStep(step); });
    group.append(edit); row.append(group); review.append(row);
  }
  const target = node('div',null,'review-row');
  target.append(node('dt','動画1本の再生目標'),node('dd',format(requiredViewsPerVideo(numeric('posts'),numeric('avd'))) + '回'));
  review.append(target);
}
function refreshControls() {
  byId('storage').textContent = storageOK ? '入力した数値は、このブラウザだけに保存します。' : 'このブラウザでは入力内容を保存できません。';
  const index = steps.indexOf(current);
  byId('position').textContent = (index+1) + ' / ' + steps.length;
  byId('progress').max = steps.length;
  byId('progress').value = index+1;
  let nextLabel = '次へ';
  if (current === confirmation) nextLabel = '試算を見る';
  else if (current.id === 'watch' || editingReview) nextLabel = '必要な再生回数を見る';
  else if (current.id === 'baseline') nextLabel = '入力内容を確認';
  byId('actionLabel').textContent = nextLabel;
  byId('back').hidden = index === 0 || editingReview;
}
function showStep(step, focus = true, baseline) {
  current = step;
  clearErrors();
  byId('results').hidden = true;
  byId('calculator').hidden = false; byId('inputIntro').hidden = false;
  const heading = byId('question');
  heading.textContent = step.title;
  byId('instruction').textContent = step.hint;
  byId('instruction').hidden = !step.hint;
  byId('baselinePanel').hidden = step.id !== 'baseline';
  if (step.id === 'baseline') renderBaseline(baseline ?? calculate(calculationInputs('baseline')));
  for (const panel of byId('panels').children) panel.hidden = panel.id !== step.id+'Panel';
  byId('panels').hidden = !step.inputs.length;
  byId('review').hidden = step.id !== 'confirm';
  if (focus) persist();
  refreshControls();
  if (step.id === 'confirm') renderReview();
  if (focus) { heading.focus({preventScroll:true}); heading.scrollIntoView({block:'nearest'}); }
}
byId('calculator').addEventListener('input',()=>{
  clearErrors(); persist(); refreshControls();
});
byId('back').addEventListener('click',()=>{
  const previous = steps[steps.indexOf(current)-1];
  editingReview = false;
  if (previous) showStep(previous);
});
async function calculateWithFeedback(kind, label) {
  const form = byId('calculator');
  const submit = byId('next');
  const controls = [...form.querySelectorAll('input,button:not(#next)')].filter(control => !control.disabled);
  const inputs = calculationInputs(kind);
  calculating = true;
  form.setAttribute('aria-busy', 'true');
  submit.setAttribute('aria-disabled', 'true');
  if (controls.includes(document.activeElement)) submit.focus();
  for (const control of controls) control.disabled = true;
  byId('actionLabel').textContent = label;
  byId('calculationSpinner').hidden = false;
  byId('actionArrow').hidden = true;
  byId('calculationStatus').textContent = label;
  try {
    const result = calculate(inputs);
    await new Promise(resolve => setTimeout(resolve, calculationFeedbackMs));
    return result;
  } catch {
    byId('calculationError').hidden = false;
    byId('calculationError').textContent = '計算できませんでした。もう一度お試しください。';
    return null;
  } finally {
    calculating = false;
    for (const control of controls) control.disabled = false;
    form.removeAttribute('aria-busy');
    submit.removeAttribute('aria-disabled');
    byId('calculationSpinner').hidden = true;
    byId('actionArrow').hidden = false;
    byId('calculationStatus').textContent = '';
    refreshControls();
  }
}
byId('calculator').addEventListener('submit', async e=>{
  e.preventDefault();
  if (calculating) return;
  clearErrors();
  byId('calculationError').hidden = true;
  refreshControls();
  if (current === confirmation) {
    for (const step of steps) if (!validate(step)) return;
    const forecast = await calculateWithFeedback('forecast', '申請時期を試算中');
    if (!forecast) return;
    persist(); renderResults(forecast);
    byId('inputIntro').hidden = true; byId('calculator').hidden = true; byId('results').hidden = false;
    byId('exportStatus').replaceChildren();
    byId('resultTitle').focus({preventScroll:true}); byId('results').scrollIntoView({block:'start'});
    return;
  }
  if (!validate(current)) return;
  const next = editingReview ? steps.find(step=>step.id === 'baseline') : steps[steps.indexOf(current)+1];
  const baseline = next.id === 'baseline'
    ? await calculateWithFeedback('baseline', '再生回数を計算中')
    : undefined;
  if (baseline === null) return;
  editingReview = false; showStep(next, true, baseline);
});
byId('revise').addEventListener('click',()=>showStep(confirmation));
let methodWasOpen;
window.addEventListener('beforeprint', () => {
  methodWasOpen = document.querySelector('.monetization-method').open;
  document.querySelector('.monetization-method').open = true;
});
window.addEventListener('afterprint', () => {
  document.querySelector('.monetization-method').open = methodWasOpen;
});
byId('print').addEventListener('click', () => window.print());
byId('copy').addEventListener('click',async()=>{
  try { await navigator.clipboard.writeText(reportText); byId('exportStatus').textContent='試算結果をコピーしました。'; }
  catch { const area=node('textarea');area.readOnly=true;area.rows=6;area.value=reportText;area.setAttribute('aria-label','コピー用の試算結果');byId('exportStatus').replaceChildren('以下の結果を選択してコピーできます。',area);area.focus();area.select(); }
});
showStep(current,false);
