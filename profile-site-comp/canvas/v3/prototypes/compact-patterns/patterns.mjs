const tabs=[...document.querySelectorAll('[data-pattern]')];
const panels=[...document.querySelectorAll('.site')];
const captions={
 a:'<strong>A｜プロフィールと活動一覧</strong>　短い自己紹介から、仕事・制作・発信を一つの流れで見せます。',
 b:'<strong>B｜プロフィールと仕事を左右に整理</strong>　人物紹介を左に置き、右側で実績と依頼内容を読めます。',
 c:'<strong>C｜目的から開く索引</strong>　開発・PR・経歴から、知りたい内容だけを開いて読めます。'
};
function selectPattern(id,focus=false){
 for(const tab of tabs){const on=tab.dataset.pattern===id;tab.setAttribute('aria-selected',String(on));tab.tabIndex=on?0:-1;if(on&&focus)tab.focus();}
 for(const panel of panels)panel.hidden=panel.id!==`pattern-${id}`;
 const caption=document.querySelector('#pattern-caption');if(caption)caption.innerHTML=captions[id];
}
tabs.forEach((tab,i)=>{
 tab.addEventListener('click',()=>{selectPattern(tab.dataset.pattern);window.scrollTo({top:0,behavior:'instant'});});
 tab.addEventListener('keydown',e=>{const n=e.key==='ArrowRight'?(i+1)%tabs.length:e.key==='ArrowLeft'?(i+tabs.length-1)%tabs.length:e.key==='Home'?0:e.key==='End'?tabs.length-1:null;if(n===null)return;e.preventDefault();selectPattern(tabs[n].dataset.pattern,true);window.scrollTo({top:0,behavior:'instant'});});
});
const filters=[...document.querySelectorAll('[data-filter]')];
filters.forEach(button=>button.addEventListener('click',()=>{
 const category=button.dataset.filter;
 for(const filter of filters)filter.setAttribute('aria-pressed',String(filter===button));
 let count=0;
 document.querySelectorAll('.a-entry').forEach(entry=>{entry.hidden=category!=='all'&&entry.dataset.category!==category;if(!entry.hidden)count++;});
 document.querySelector('#filter-result').textContent=`${count}件を表示しています`;
}));
