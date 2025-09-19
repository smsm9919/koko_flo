
// Auto S3 uploader for product form
(function(){
  function ready(fn){ if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded', fn);} else {fn();} }
  ready(function(){
    const form=document.querySelector('form'); if(!form) return;
    const file=document.querySelector('input[type=file]'); if(!file) return;
    let outUrl=document.querySelector('[name=image_url]'); if(!outUrl){ outUrl=document.createElement('input'); outUrl.type='hidden'; outUrl.name='image_url'; form.appendChild(outUrl); }
    let outKey=document.querySelector('[name=image_key]'); if(!outKey){ outKey=document.createElement('input'); outKey.type='hidden'; outKey.name='image_key'; form.appendChild(outKey); }
    let btn=document.getElementById('upload_s3_btn'); if(!btn){ btn=document.createElement('button'); btn.type='button'; btn.id='upload_s3_btn'; btn.className='btn'; btn.textContent='رفع الصورة للسحابة'; form.insertBefore(btn, form.firstChild); }
    const st=document.createElement('span'); st.id='upload_s3_status'; st.style.margin='0 8px'; btn.after(st);
    async function up(){
      if(!file.files || !file.files[0]){ st.textContent='اختر ملف'; return false; }
      st.textContent='تهيئة...';
      const init=await fetch('/upload-s3',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:file.files[0].name,type:file.files[0].type})});
      const cfg=await init.json().catch(()=>({ok:false,error:'bad json'}));
      if(!cfg.ok){ return await autoS3FallbackUpload(file.files[0], st, outUrl, outKey); }
      const fd=new FormData(); Object.entries(cfg.fields).forEach(([k,v])=>fd.append(k,v)); fd.append('file', file.files[0]);
      st.textContent='جار الرفع...';
      const up=await fetch(cfg.url,{method:'POST',body:fd});
      if(up.status===204){ outUrl.value=cfg.public_url; outKey.value=cfg.key; st.textContent='تم الرفع ✓'; return true; }
      st.textContent='فشل الرفع'; return false;
    }
    btn.addEventListener('click', up);
    form.addEventListener('submit', function(e){
      if(outUrl.value) return true;
      if(file.files && file.files[0]){ e.preventDefault(); up().then(ok=>{ if(ok) form.submit(); }); }
    });
    console.log('[auto_s3] injected');
  });
})();

// Fallback to /upload-imgbb if /upload-s3 init fails
async function autoS3FallbackUpload(file, st, outUrl, outKey){
  const fd=new FormData(); fd.append('file', file);
  const r=await fetch('/upload-imgbb',{method:'POST', body: fd});
  const d=await r.json().catch(()=>({ok:false}));
  if(d.ok && d.public_url){ outUrl.value=d.public_url; outKey.value='imgbb'; st.textContent='تم الرفع ✓ (ImgBB)'; return true; }
  st.textContent='فشل الرفع (ImgBB)'; return false;
}
