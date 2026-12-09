# V0.4 集成候选版验收报告

日期2026-12-09。基线：本地main b1dcb2a，GitHub main cb6abe01（两者内容基线一致，历史不同）；首个本次增量提交b704049。项目未重新初始化，未修改独立Agent仓库。

审计：保留12个Skills、两条学习路径、Python研究核心/SQLite、Nuclei/Burp解析、规则与报告、内置SQLi/XSS验证、Web工作台、Bridge、Provider及Java扩展。新增统一工具注册/Windows有限目录发现、VMX靶场中心、离线逆向适配、MQTT本机操作、确定性工作流、多格式报告、Skills目录及首启引导。新增表使用CREATE TABLE IF NOT EXISTS，不移除原记录。

## 自动化与实际工具证据

- 历史28测试保留。本轮35测试：tests/v0.4-centers-test-run.txt；后续38测试：tests/oneshot-test-run.txt；最终补丁重跑结果：tests/oneshot-final-test-run.txt，40项通过，17.099秒。
- 命令：python -m unittest discover -s tests -v。测试使用临时SQLite、虚构/本机数据。覆盖无AI主流程、授权阻断、认证/Origin/CSRF、二进制与无响应、去重、非法格式/大小、Mock AI/工具错误、VM确认、工作流恢复及报告。
- TShark：本机4.6.10，读取examples/research/fictional-dns.pcap，1条回环DNS；tests/tshark-real-result.json。不进行在线抓包。
- VMware：实际vmrun list成功，0台运行虚拟机；未启动用户VM、未恢复用户快照。版本/运行详情未保存独立原始日志，不将此项扩大为VM生命周期验证。
- Burp：JDK21 javac编译并jar打包6633字节产物，release/附SHA256。没有Gradle/JUnit执行结果，没有BurpGUI加载结果。
- 浏览器：真实工作台六入口可加载，点击“创建演示项目”返回task4/finding5/policy6并写库。后续CDP操作超时阻断，完整界面验收未完成。新增向导未作完整浏览器验收。
- 实际AI：无凭据，未执行；Mock仅证明协议和错误处理。Ollama兼容未证明。

## 降级与未实现

固定Web工作流可停止后续步骤，不能即时取消已运行同步进程。TShark缺失时现可保存抓包原始字节并标记unavailable，配置工具后重新解析。支持确认后下载原文件，再用本机Wireshark打开；不通过接口读取任意文件路径。逆向C样例源码已提供，本机GCC已编译PE（未运行），尚未完成IDA/Ghidra联合验收。MQTT离线消息样例与真实收发未验收。网络拓扑目前显示配置关系，未实现交互拓扑图。报告HTML可打印PDF，无独立PDF引擎。未经确认的Yakit私有接口、自动扫描、任意远程命令、自动赏金提交不支持。

## 发布边界

此版本可使用无AI主流程，不能称作所有工具“全部实测完成”。Blocked项目有docs/ACCEPTANCE.md具体Windows步骤和日志模板；用户补齐环境后可继续验收。发布源码与独立JAR，不包含本地原始研究库或下载的软件安装器。


## 补充实际运行

TShark pcapng与all/dns/tcp/http/icmp/mqtt固定过滤已通过，首次版本命令5秒超时，重试通过：tests/tshark-pcapng-real-result.json。无害sample.c由本机GCC成功编译为sample.exe，未执行：tests/reverse-build-result.json。前端app.js/setup.js均通过node --check。

## 抓包归档增补

新增capture_bytes表保存原始BLOB，展示/报告仅含元数据与SHA256。支持同任务按字节哈希去重、未安装工具降级、失败保留原文件、重新解析和明确确认后的下载。无TShark路径和失败/重试使用Mock验证；真实TShark验收沿用独立实际运行记录，不将Mock计为真实解析。全量测试记录：tests/capture-archive-test-run.txt。新增下载按钮尚未完整GUI验收。
