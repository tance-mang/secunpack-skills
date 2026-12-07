let token='',records=[],draft='';const $=id=>document.getElementById(id);
async function refresh(){const r=await fetch('/api/state');const s=await r.json();token=s.token;records=s.records;for(const kind of ['task','finding','policy']){const old=$(kind).value;$(kind).replaceChildren();for(const r of records.filter(r=>r.kind===kind)){const o=document.createElement('option');o.value=r.id;o.textContent=`#${r.id} ${r.data.title||r.data.type||'项目规则'} ${r.data.status||r.data.verification||''}`;$(kind).append(o)}if([...$(kind).options].some(o=>o.value===old))$(kind).value=old}showEvidence()}
function showEvidence(){$('evidence').textContent=JSON.stringify(records.find(r=>r.id==$('finding').value)?.data||{},null,2)}
async function act(name,data={}){$('status').textContent='正在执行，请稍候…';document.querySelectorAll('button').forEach(b=>b.disabled=true);try{const r=await fetch('/api/'+name,{method:'POST',headers:{'Content-Type':'application/json','X-CSRF-Token':token},body:JSON.stringify(data)});const v=await r.json();if(!r.ok)throw Error(v.error);$('result').textContent=typeof v.result==='string'?v.result:JSON.stringify(v.result,null,2);if(name==='report')draft=v.result;if(name==='tools')$('toolsResult').textContent=JSON.stringify(v.result,null,2);await refresh();$('status').textContent='已完成；请查看结果及下一步条件。'}catch(e){$('status').textContent='操作失败：'+e.message}finally{document.querySelectorAll('button').forEach(b=>b.disabled=false);$('download').disabled=!draft}}
$('taskForm').onsubmit=e=>{e.preventDefault();const d=Object.fromEntries(new FormData(e.target));d.scope=d.scope.split('\n').map(s=>s.trim()).filter(Boolean);act('task',d)};
$('demo').onclick=()=>act('demo');$('tools').onclick=()=>act('tools');$('edit').onclick=()=>act('edit',{task:$('task').value,title:$('editTitle').value,status:$('taskStatus').value});
$('import').onclick=async()=>{const f=$('file').files[0];if(!f||f.size>2*1024*1024){$('status').textContent='请选择不超过 2 MiB 的文件';return}await act($('format').value==='policy'?'policy':'import',{task:$('task').value,format:$('format').value,text:await f.text()})};
for(const name of ['verify','retest','check','report'])$(name).onclick=()=>act(name,{finding:$('finding').value,policy:$('policy').value,case:$('case').value});$('finding').onchange=showEvidence;
$('download').onclick=()=>{const u=URL.createObjectURL(new Blob([draft],{type:'text/markdown;charset=utf-8'}));const a=document.createElement('a');a.href=u;a.download='secunpack-draft.md';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)};refresh().catch(e=>$('status').textContent=e.message);

for(const name of ['pair','unpair','bridge-status'])$(name).onclick=()=>act(name);

$('ai-config').onclick=async()=>{await act('ai-config',{base:$('aiBase').value,model:$('aiModel').value,key:$('aiKey').value,limit:$('aiLimit').value});$('aiKey').value=''};
$('ai-preview').onclick=()=>act('ai-preview',{finding:$('finding').value});$('ai-send').onclick=()=>act('ai-send');$('ai-off').onclick=()=>act('ai-off');

for(const name of ['lab-start','lab-stop','lab-status'])$(name).onclick=()=>act(name);
$('tool-config').onclick=()=>act('tool-config',{name:$('toolName').value,path:$('toolPath').value});$('tool-test').onclick=()=>act('tool-test',{name:$('toolName').value});
$('pcap-import').onclick=async()=>{const f=$('pcap').files[0];if(!f||f.size>1048576){$('status').textContent='请选择最大 1 MiB 抓包';return}const bytes=new Uint8Array(await f.arrayBuffer());let binary='';for(const b of bytes)binary+=String.fromCharCode(b);act('pcap',{task:$('task').value,data:btoa(binary)})};
