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
