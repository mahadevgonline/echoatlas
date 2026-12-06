(()=>{
const tiles=()=>L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; OpenStreetMap contributors'});
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function geocode(q){const r=await fetch('https://nominatim.openstreetmap.org/search?format=json&limit=1&q='+encodeURIComponent(q));return (await r.json())[0]}

/* main memory map */
const el=document.getElementById('map');
if(el){
  const map=L.map(el,{zoomControl:true}).setView([8.5241,76.9366],11); tiles().addTo(map);
  const cluster=L.markerClusterGroup(); map.addLayer(cluster); let pick=null;
  async function load(){
    const q=new URLSearchParams(new FormData(document.getElementById('filters'))); 
    const d=await (await fetch(el.dataset.api+'?'+q)).json(); cluster.clearLayers();
    d.memories.forEach(m=>{L.marker([m.lat,m.lng]).bindPopup(`<div class="pop">${m.cover?`<img src="${esc(m.cover)}" alt="">`:''}<strong>${esc(m.title)}</strong><br><small>${esc(m.place)} · ${esc(m.category)} · ${m.date}</small><p class="mb-1 mt-1">${esc(m.excerpt)}…</p><a href="/memory/${m.id}/">Open memory</a></div>`,{minWidth:220}).addTo(cluster)});
    document.getElementById('count').textContent=d.memories.length+' memories';
  }
  document.getElementById('filters').addEventListener('input',load); document.getElementById('filters').addEventListener('submit',e=>e.preventDefault());
  document.getElementById('place-search').addEventListener('submit',async e=>{e.preventDefault();
    const r=await geocode(e.target.q.value); if(r) map.flyTo([+r.lat,+r.lon],14); else alert('Place not found. Try a more specific name.')});
  map.on('click',e=>{if(pick)map.removeLayer(pick);pick=L.marker(e.latlng).addTo(map)
    .bindPopup(`<div class="pop">Add a memory here?<br><a class="btn btn-sun btn-sm mt-2" href="${el.dataset.create}?lat=${e.latlng.lat.toFixed(6)}&lng=${e.latlng.lng.toFixed(6)}">Create memory</a></div>`).openPopup()});
  load();
}

/* location picker in the create form */
const pm=document.getElementById('pickmap');
if(pm){
  const lat=document.getElementById('id_latitude'), lng=document.getElementById('id_longitude'), name=document.getElementById('id_place_name');
  const u=new URLSearchParams(location.search); let m=null;
  const map=L.map(pm).setView([+(lat.value||u.get('lat')||8.5241),+(lng.value||u.get('lng')||76.9366)],lat.value||u.get('lat')?15:11); tiles().addTo(map);
  function set(ll,reverse){lat.value=ll.lat.toFixed(6);lng.value=ll.lng.toFixed(6);if(m)map.removeLayer(m);m=L.marker(ll).addTo(map);
    document.getElementById('coords').textContent=lat.value+', '+lng.value;
    if(reverse&&!name.value) fetch(`https://nominatim.openstreetmap.org/reverse?format=json&lat=${ll.lat}&lon=${ll.lng}`).then(r=>r.json()).then(d=>{if(d.display_name&&!name.value)name.value=d.display_name.split(',').slice(0,2).join(',')}).catch(()=>{})}
  map.on('click',e=>set(e.latlng,true));
  if(lat.value||u.get('lat')){if(!lat.value){lat.value=u.get('lat');lng.value=u.get('lng')}set({lat:+lat.value,lng:+lng.value},true)}
  document.getElementById('geo').addEventListener('submit',async e=>{e.preventDefault();const r=await geocode(e.target.q.value);
    if(r){map.flyTo([+r.lat,+r.lon],15);set({lat:+r.lat,lng:+r.lon},false);if(!name.value)name.value=e.target.q.value}else alert('Place not found.')});
}

/* voice recorder */
const rec=document.getElementById('rec');
if(rec){
  const input=document.getElementById('id_audio'), prev=document.getElementById('rec-prev'); let mr,chunks=[];
  rec.onclick=async()=>{
    if(!window.MediaRecorder||!navigator.mediaDevices) return alert('Recording is not supported in this browser. Upload an audio file instead.');
    if(mr&&mr.state==='recording'){mr.stop();return}
    try{const s=await navigator.mediaDevices.getUserMedia({audio:true});mr=new MediaRecorder(s);chunks=[];
      mr.ondataavailable=e=>chunks.push(e.data);
      mr.onstop=()=>{s.getTracks().forEach(t=>t.stop());const type=mr.mimeType.split(';')[0]||'audio/webm',ext=type.includes('ogg')?'ogg':'webm';
        const f=new File(chunks,'recording.'+ext,{type});const dt=new DataTransfer();dt.items.add(f);input.files=dt.files;
        prev.src=URL.createObjectURL(f);prev.hidden=false;rec.textContent='Record again';rec.classList.remove('on')};
      mr.start();rec.textContent='Stop recording';rec.classList.add('on')}
    catch(e){alert('Microphone access was blocked. Allow it in your browser, or upload a file.')}};
}
})();
