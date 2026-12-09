// First-run guide. Each action calls the same real backend used by the workspace.
const setup = document.createElement('section');
setup.id = 'setup';
setup.innerHTML = '<h2>首次运行向导</h2><p id="setup-step"></p><pre id="setup-result"></pre><button id="setup-run">执行当前步骤</button><button id="setup-next">跳过 / 下一步</button><button id="setup-close">完成并进入工作台</button>';
document.querySelector('main').prepend(setup);
const setupSteps = [
  ['1 / 5 检查 Python 与本机环境', 'environment'],
  ['2 / 5 检测工具；路径可在工具中心修正', 'center-list'],
  ['3 / 5 AI 为可选项；无 Key 可直接跳过', null],
  ['4 / 5 创建虚构演示任务、线索和政策', 'demo'],
  ['5 / 5 启动本机 Web 实验（仅 127.0.0.1）', 'lab-start']
];
let setupIndex = 0;
function setupRender() { $('setup-step').textContent = setupSteps[setupIndex][0]; }
$('setup-run').onclick = async () => {
  const action = setupSteps[setupIndex][1];
  if (!action) { switchTab('AI'); $('setup-result').textContent = '在 AI 页面配置，或直接跳过。默认不发送数据。'; return; }
  await act(action);
  $('setup-result').textContent = $('status').textContent + '\n' + $('result').textContent;
};
$('setup-next').onclick = () => { setupIndex = Math.min(setupIndex + 1, setupSteps.length - 1); setupRender(); };
$('setup-close').onclick = () => { localStorage.setItem('secunpack-setup-v04', 'done'); setup.hidden = true; switchTab('研究'); };
setup.hidden = localStorage.getItem('secunpack-setup-v04') === 'done';
setupRender();
const reopen = document.createElement('button'); reopen.textContent = '重新打开初始化向导';
reopen.onclick = () => { setup.hidden = false; setup.scrollIntoView(); };
document.querySelector('header').append(reopen);
const protocol = document.createElement('select'); protocol.id = 'pcap-protocol';
for (const name of ['all','dns','tcp','http','icmp','mqtt']) {
  const option = document.createElement('option'); option.value = name; option.textContent = name === 'all' ? '全部协议' : name.toUpperCase(); protocol.append(option);
}
$('pcap').before(protocol);
const captureId = document.createElement('input'); captureId.id = 'capture-id'; captureId.type = 'number'; captureId.placeholder = '抓包证据编号（导入结果中查看）';
const retryCapture = document.createElement('button'); retryCapture.textContent = '重新解析已存抓包';
retryCapture.onclick = () => act('pcap-parse',{id:captureId.value,protocol:protocol.value});
const downloadCapture = document.createElement('button'); downloadCapture.textContent = '下载原始抓包';
downloadCapture.onclick = async () => {
  if (!confirm('原始抓包未脱敏，可能含凭据与个人信息。确认仅下载到本机？')) return;
  try {
    const response = await fetch('/api/pcap-export',{method:'POST',headers:{'Content-Type':'application/json','X-CSRF-Token':token},body:JSON.stringify({id:captureId.value,confirmed:true})});
    const result = await response.json(); if (!response.ok) throw Error(result.error);
    const bytes = Uint8Array.from(atob(result.result.data),c=>c.charCodeAt(0));
    const url = URL.createObjectURL(new Blob([bytes],{type:'application/octet-stream'}));
    const a = document.createElement('a'); a.href = url; a.download = result.result.filename; a.click(); setTimeout(()=>URL.revokeObjectURL(url),1000);
    $('status').textContent = '原始抓包已下载；可使用本机 Wireshark 打开。';
  } catch(e) { $('status').textContent = '下载失败：'+e.message; }
};
$('pcap-import').after(captureId,retryCapture,downloadCapture);
