(()=>{
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
const root=document.documentElement;

/* ---------- Sunscroll ---------- */
const PHASES=[ // dawn, morning, noon, golden hour, dusk
 ['#f9cfae','#fde0c8'],['#fbe6c0','#fdf3dc'],['#fdf1d6','#fff9ec'],['#f6b565','#fbd9a0'],['#6b4a7e','#c98a8f']];
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)), mix=(a,b,t)=>a.map((v,i)=>Math.round(v+(b[i]-v)*t));
function setSun(p){
  p=Math.min(1,Math.max(0,p)); const f=p*(PHASES.length-1), i=Math.min(PHASES.length-2,Math.floor(f)), t=f-i;
  const c=k=>`rgb(${mix(hex(PHASES[i][k]),hex(PHASES[i+1][k]),t)})`;
  root.style.setProperty('--sky-a',c(0)); root.style.setProperty('--sky-b',c(1));
  root.style.setProperty('--sun-progress',p.toFixed(3));
  root.style.setProperty('--sun-x',(8+84*p)+'%'); root.style.setProperty('--sun-y',(78-Math.sin(Math.PI*p)*58)+'%');
  root.dataset.night=p>.9?'1':'0';
}
const sky=$('.sky'); const mode=document.body.dataset.sun||'scroll'; let manual=localStorage.getItem('ea-theme');
const MANUAL={sunrise:.04,golden:.72,midnight:1};
function update(){
  if(manual&&MANUAL[manual]!==undefined) return setSun(MANUAL[manual]);
  if(mode==='scroll'){const h=document.documentElement.scrollHeight-innerHeight;setSun(h>0?scrollY/h:0)}
  else setSun(parseFloat(mode)||0);
}
if(sky){let ticking=false;addEventListener('scroll',()=>{if(!ticking){ticking=true;requestAnimationFrame(()=>{update();ticking=false})}},{passive:true});update()}
$$('.theme-toggle button').forEach(b=>{b.setAttribute('aria-pressed',String((manual||'auto')===b.dataset.t));
 b.onclick=()=>{manual=b.dataset.t==='auto'?null:b.dataset.t;manual?localStorage.setItem('ea-theme',manual):localStorage.removeItem('ea-theme');
  $$('.theme-toggle button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));update()}});

/* ---------- Liquid Glass light-follow ---------- */
document.addEventListener('pointermove',e=>{const g=e.target.closest&&e.target.closest('.glass');if(!g)return;
 const r=g.getBoundingClientRect();g.style.setProperty('--mx',(e.clientX-r.left)+'px');g.style.setProperty('--my',(e.clientY-r.top)+'px')},{passive:true});

/* ---------- Photo Trail ---------- */
const stage=$('.trail-stage');
if(stage&&!reduce){
  let photos=JSON.parse(stage.dataset.photos||'[]');
  const fallback=['#f6c9a8','#ffe0a3','#d9c4e8','#bfe0e6','#f3d1c8'];
  const pool=Array.from({length:8},(_,i)=>{const im=document.createElement('img');im.className='trail-img';im.alt='';
    if(photos.length) im.src=photos[i%photos.length]; else {im.src="data:image/svg+xml,"+encodeURIComponent(`<svg xmlns='http://www.w3.org/2000/svg' width='150' height='190'><rect width='150' height='190' fill='${fallback[i%5]}'/><circle cx='105' cy='45' r='22' fill='#fff7' /></svg>`)}
    stage.prepend(im);return {el:im,t:0,live:false,x:0,y:0,rot:0}});
  let idx=0,lx=null,ly=null,dist=0,photoIdx=0;
  function spawn(x,y){const p=pool[idx++%pool.length];if(photos.length)p.el.src=photos[photoIdx++%photos.length];
    p.x=x;p.y=y;p.t=performance.now();p.rot=(Math.random()-.5)*16;p.live=true}
  function move(x,y){const r=stage.getBoundingClientRect();x-=r.left;y-=r.top;
    if(lx!==null){dist+=Math.hypot(x-lx,y-ly)} lx=x;ly=y; if(dist>80||lx===null){dist=0;spawn(x,y)}}
  stage.addEventListener('pointermove',e=>{if(e.pointerType==='mouse')move(e.clientX,e.clientY)},{passive:true});
  if(matchMedia('(pointer:coarse)').matches){let a=0;setInterval(()=>{const r=stage.getBoundingClientRect();a+=.9;
    spawn(r.width/2+Math.cos(a)*r.width*.32,r.height/2+Math.sin(a*1.3)*r.height*.25)},700)}
  (function loop(now){pool.forEach(p=>{if(!p.live)return;const k=(now-p.t)/1400;
    if(k>=1){p.live=false;p.el.style.opacity=0;return}
    const s=.6+.5*Math.min(1,k*3), o=k<.2?k/.2:1-(k-.2)/.8;
    p.el.style.opacity=o.toFixed(2);p.el.style.transform=`translate3d(${p.x-75}px,${p.y-95-k*28}px,0) rotate(${p.rot}deg) scale(${s})`});
    requestAnimationFrame(loop)})(performance.now());
}

/* ---------- Then & Now slider ---------- */
$$('.ba').forEach(b=>{const i=$('input',b);i.addEventListener('input',()=>b.style.setProperty('--pos',i.value+'%'))});
})();
