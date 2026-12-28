import {roles,presets,adoptedPreset,typographyCss} from './scales.mjs';
const storageKey='miyabiya-typography-review-v3-three-sizes-'+adoptedPreset;
const frame=document.querySelector('#type-frame');
const fields=document.querySelector('#size-fields');
const original=document.querySelector('#show-original');
document.querySelector('#role-settings').open=!matchMedia('(max-width:1020px)').matches;
let observer;
let state={preset:adoptedPreset,values:structuredClone(presets[adoptedPreset].values)};
try{
  const saved=JSON.parse(localStorage.getItem(storageKey));
  if(saved&&presets[saved.preset]&&Array.isArray(saved.values)&&saved.values.length===roles.length&&saved.values.every((n,i)=>Number.isFinite(n)&&n>=roles[i].min&&n<=roles[i].max))state=saved;
}catch{}
fields.innerHTML=roles.map((role,i)=>`<tr><td>${role.label}<small>${role.hint}</small></td><td><input type="number" min="${role.min}" max="${role.max}" step="1" inputmode="numeric" data-row="${i}" aria-label="${role.label}の文字サイズ" value="${state.values[i]}"></td></tr>`).join('');
function modified(){return state.values.some((n,i)=>n!==presets[state.preset].values[i]);}
function settings(){return {案:presets[state.preset].label+(modified()?'（調整済み）':''),単位:'px',PCとスマホ共通:true,項目:Object.fromEntries(roles.map((r,i)=>[r.label,state.values[i]]))};}
function css(){return typographyCss(state);}
function apply(){
  try{
    const doc=frame.contentDocument;
    if(!doc?.body?.classList.contains('compact-local'))return;
    let style=doc.querySelector('#typography-review-style');
    if(!style){style=doc.createElement('style');style.id='typography-review-style';doc.head.append(style);}
    style.textContent=original.checked?'':css();
    requestAnimationFrame(report);
  }catch{}
}
function report(){
  try{
    const doc=frame.contentDocument,win=frame.contentWindow;
    const sample=doc.querySelector('.a-entry p:not(.entry-type):not(.work-owner),.focus-section p:not(.focus-note):not(.focus-result):not(.focus-kicker),.choice-description,#pricing-wizard .simulator-launch>div>p');
    const size=element=>element?parseFloat(win.getComputedStyle(element).fontSize):null;
    const title=size(doc.querySelector('h1')),body=size(sample),width=doc.documentElement.clientWidth;
    const inputSizes=[...doc.querySelectorAll('input:not([type="checkbox"]):not([type="radio"]):not([type="hidden"]):not([type="submit"]),select,textarea')].filter(e=>e.getClientRects().length).map(size);
    const inputMin=inputSizes.length?Math.min(...inputSizes):null;
    const textSizes=[...doc.body.querySelectorAll('*')].filter(e=>{
      if(e.closest('script,style,template,[aria-hidden="true"],.sr-only')||!e.getClientRects().length)return false;
      return [...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());
    }).map(size);
    const sizes=[...new Set([...textSizes,...inputSizes])].sort((a,b)=>a-b);
    const output=document.querySelector('#actual-sizes');
    output.textContent=`表示中：幅${width}px${title?' ／ タイトル'+title+'px':''}${body?' ／ 本文'+body+'px':''}${inputMin?' ／ 入力欄'+inputMin+'px':''}`;
    output.dataset.title=String(title);output.dataset.body=String(body);output.dataset.width=String(width);
    output.dataset.inputMin=String(inputMin);
    output.dataset.overflow=String(doc.documentElement.scrollWidth>width);
    output.dataset.sizes=sizes.join(',');
  }catch{}
}
function update(){
  document.querySelectorAll('[data-preset]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.preset===state.preset)));
  document.querySelector('#preset-description').textContent=modified()?presets[state.preset].label+'案をもとに、3サイズを調整しています。':presets[state.preset].description;
  document.querySelector('#preview-status').textContent=original.checked?'現在のサイトの文字サイズを表示しています':presets[state.preset].label+'案'+(modified()?'（調整済み）':'')+'を表示しています。';
  document.querySelector('#settings').value=JSON.stringify(settings(),null,2);
  try{localStorage.setItem(storageKey,JSON.stringify(state));}catch{}
  apply();
}
function reset(preset){
  state={preset,values:structuredClone(presets[preset].values)};
  for(const input of fields.querySelectorAll('input'))input.value=state.values[Number(input.dataset.row)];
  original.checked=false;document.querySelector('#status').textContent='';update();
}
document.querySelectorAll('[data-preset]').forEach(button=>button.onclick=()=>reset(button.dataset.preset));
fields.addEventListener('input',e=>{
  const input=e.target;if(!input.matches('input')||!input.checkValidity()||input.value==='')return;
  state.values[Number(input.dataset.row)]=input.valueAsNumber;
  original.checked=false;document.querySelector('#status').textContent='文字サイズを調整しました。';update();
});
fields.addEventListener('change',e=>{
  const input=e.target;if(!input.matches('input')||(input.value!==''&&input.checkValidity()))return;
  input.value=state.values[Number(input.dataset.row)];
  document.querySelector('#status').textContent='設定できる範囲の数値を入力してください。直前の値に戻しました。';
});
original.onchange=update;
document.querySelector('#reset').onclick=()=>reset(state.preset);
document.querySelector('#copy').onclick=async()=>{
  const text=JSON.stringify(settings(),null,2);
  try{await navigator.clipboard.writeText(text);document.querySelector('#status').textContent='設定をコピーしました。このチャットに貼り付けると、調整した数値を共有できます。';}
  catch{document.querySelector('#role-settings').open=true;document.querySelector('#settings').closest('details').open=true;document.querySelector('#settings').select();document.querySelector('#status').textContent='下の設定を選択しました。コピーしてこのチャットに貼り付けてください。';}
};
document.querySelector('#preview-page').onchange=e=>{original.checked=false;frame.src=e.target.value;update();};
document.querySelector('#preview-width').onchange=e=>{
  const width=e.target.value;document.querySelector('#viewport').classList.toggle('narrow',!!width);
  document.querySelector('#viewport').style.setProperty('--preview-width',(width||390)+'px');
};
new ResizeObserver(()=>requestAnimationFrame(report)).observe(frame);
frame.addEventListener('load',()=>{
  observer?.disconnect();apply();
  try{const page=document.querySelector('#preview-page');const path=frame.contentWindow.location.pathname;if([...page.options].some(o=>o.value===path))page.value=path;}catch{}
  try{observer=new MutationObserver(report);observer.observe(frame.contentDocument.body,{subtree:true,childList:true});}catch{}
});
update();
