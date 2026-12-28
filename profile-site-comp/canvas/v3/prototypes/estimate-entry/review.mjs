const dock=document.querySelector('#estimate-entry-dock');
if(dock){
  const region=document.querySelector('#product-pr');
  let visible=false;
  const update=()=>{dock.hidden=!visible&&!dock.contains(document.activeElement);};
  const observer=new IntersectionObserver(entries=>{visible=entries.some(entry=>entry.isIntersecting);update();},{threshold:.12});
  observer.observe(region);
  dock.addEventListener('focusout',()=>queueMicrotask(update));
  window.addEventListener('pagehide',()=>observer.disconnect(),{once:true});
}
const compareTab=document.querySelector('#compare-tab');
if(compareTab){
  const contextTab=document.querySelector('#context-tab');
  const compare=document.querySelector('#compare-view');
  const context=document.querySelector('#context-view');
  const select=document.querySelector('#context-choice');
  const frame=document.querySelector('#context-frame');
  frame.addEventListener('load',()=>document.querySelector('#review-top').scrollIntoView({block:'start',behavior:'instant'}));
  function setView(name){const overview=name==='compare';compare.hidden=!overview;context.hidden=overview;compareTab.setAttribute('aria-selected',String(overview));contextTab.setAttribute('aria-selected',String(!overview));compareTab.tabIndex=overview?0:-1;contextTab.tabIndex=overview?-1:0;}
  function preview(id,moveFocus=false){select.value=id;frame.src=id+'.html#product-pr';frame.title=select.selectedOptions[0].text+'をトップページで確認';setView('context');if(moveFocus)contextTab.focus();document.querySelector('#review-top').scrollIntoView({block:'start',behavior:'instant'});}
  document.querySelectorAll('[data-preview]').forEach(button=>button.addEventListener('click',()=>preview(button.dataset.preview,true)));
  select.addEventListener('change',()=>preview(select.value));
  compareTab.addEventListener('click',()=>setView('compare'));
  contextTab.addEventListener('click',()=>{if(!frame.getAttribute('src'))preview(select.value);else setView('context');});
  const tabs=[compareTab,contextTab];tabs.forEach((tab,index)=>tab.addEventListener('keydown',event=>{if(!['ArrowLeft','ArrowRight','Home','End'].includes(event.key))return;event.preventDefault();const next=event.key==='Home'?0:event.key==='End'?1:1-index;tabs[next].click();tabs[next].focus();}));
}
