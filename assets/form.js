{
// 届け先：草さんのGoogleスプレッドシートにつないだ受け取り口（お申し込み・お問い合わせ共通）
const TODOKESAKI='https://script.google.com/macros/s/AKfycbz7lziden9wU7AT8a7vAFuru658h9ShTc-_W_Htq-0wEneaiQcufO1J3r0ccSLQuT9f/exec';
const $=i=>document.getElementById(i),f=$('f'),btn=f.querySelector('.btn'),NA=f.dataset.na;
const hissu=[...f.querySelectorAll('[required]')];
const miru=r=>{const v=r.value.trim();
  if(!v)return r.dataset.ayamari;
  return r.type==='email'&&!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)?'メールアドレスの形を、もう一度お確かめください。':''};
const tashikameru=r=>{const m=miru(r);$('e-'+r.id).textContent=m;r.setAttribute('aria-invalid',!!m);return !m};
for(const r of hissu)r.addEventListener('input',()=>{if($('e-'+r.id).textContent)tashikameru(r)});
// 送り直しても二重に書きとめられないよう、送り終えるまでは同じ番号を使う
const id=Date.now().toString(36)+Math.random().toString(36).slice(2,10);
// 受け取り口は、しばらく使われないと動きだしに時間がかかる。書きはじめる前に、空の知らせで起こしておく（何も記録されない）
let okoshita=0;
const okosu=()=>{if(Date.now()-okoshita<120000)return;okoshita=Date.now();fetch(TODOKESAKI,{method:'POST',body:new URLSearchParams()}).catch(()=>{})};
okosu();f.addEventListener('focusin',okosu);

const matsu=ms=>new Promise(r=>setTimeout(r,ms));
let okuruchu=false,basho=0;
f.addEventListener('submit',async e=>{
  e.preventDefault();
  if(okuruchu)return;
  const ng=hissu.filter(r=>!tashikameru(r));
  if(ng.length){ng[0].focus();return}
  okuruchu=true;$('todokazu').hidden=true;
  const moto=new FormData(f),d=new URLSearchParams(moto);
  if(moto.has('shitta'))d.set('shitta',moto.getAll('shitta').join('、'));
  // 受け取り口に欄がない項目（data-matome）は、見出しをつけて「内容」ひとつにまとめて送る
  const mt=[...f.querySelectorAll('[data-matome]')];
  if(mt.length){d.set('naiyo',[`【${f.dataset.dai}】`,...mt.map(r=>r.dataset.matome+'：'+(r.value.trim()||'（記入なし）'))].join('\n'));mt.forEach(r=>d.delete(r.name))}
  d.set('mado',f.dataset.mado);d.set('id',id);
  // 届くのを待たずに、すぐ画面を変える。「受けとりました」と出すのは、届いたと確かめてから
  basho=scrollY;
  $('orei').innerHTML=NA+'を、<br>お送りしています。';
  $('matsu').hidden=false;$('uketotta').hidden=true;
  $('kaku').hidden=true;$('todoita').hidden=false;
  scrollTo({top:0,behavior:'instant'});$('orei').focus({preventScroll:true});
  let ok=false;
  const c=new AbortController(),t=setTimeout(()=>c.abort(),40000);
  try{
    // keepalive：待たずにページを閉じても、送信は続く
    const [k]=await Promise.all([fetch(TODOKESAKI,{method:'POST',body:d,signal:c.signal,keepalive:true}),matsu(1200)]);
    ok=(await k.json()).ok===true;
  }catch(_){}
  clearTimeout(t);okuruchu=false;
  if(!ok){
    $('todoita').hidden=true;$('kaku').hidden=false;$('todokazu').hidden=false;
    scrollTo({top:basho,behavior:'instant'});btn.focus({preventScroll:true});return;
  }
  $('ate').textContent=$('meru').value.trim();
  $('orei').innerHTML=NA+'を、<br>受けとりました。';
  $('matsu').hidden=true;$('uketotta').hidden=false;f.reset();
});
}
