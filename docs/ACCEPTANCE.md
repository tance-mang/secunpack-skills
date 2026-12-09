# Windows 验收操作

日期：2026-12-09。逐项在 acceptance-log-template.json 填入实际版本、命令/操作、时间、结果和证据文件。无环境填写 BLOCKED，不用Mock代替。

1. 双击 Start-SecUnpack.cmd；首启向导检查环境、检测工具、跳过AI、创建演示、启动Web。预期只显示127.0.0.1监听；未安装工具不阻断演示。
2. 研究页选任务/Finding/政策；验证→预检查→报告→复测。下载Markdown并人工确认；JSON必须可被JSON解析，HTML可浏览器打印PDF。
3. 导入 examples/research/ 下Nuclei与Burp XML；重复导入应显示重复。混入越界URL应拒绝该记录，错误Base64应显示失败。
4. 工具中心生成Bridge配对令牌。在Burp Extensions → Installed → Add安装release JAR。扩展填本机地址、任务ID、令牌，Test connection。对本机授权实验抓包右键Send to SecUnpack；分别单条、批量、无响应。核对数量、请求响应、哈希、脱敏副本和报告。记录真实Burp版本和Community/Pro。此项本轮BLOCKED。
5. TShark路径指向实际安装，导入fictional-dns.pcap；DNS过滤应显示1条，TCP过滤0条。自备授权pcapng重复核对。不得把文件导入当实时抓包。
6. Yakit实际启动后导出分析JSON再导入；IDA在许可支持IDAPython时执行导出脚本；Ghidra配置analyzeHeadless后上传自行编译sample.c的PE/ELF。记录functions/strings而非只记录进程。
7. 配置MQTTX CLI和Mosquitto，启动18883隔离Broker，确认发布secunpack/demo虚构消息，再订阅并核对。超时属于失败；本轮缺CLI/Broker。
8. 专用VMX只使用Host-only/LAN Segment，查询/启动/创建测试快照，再预览并二次确认恢复。不使用个人重要VM。记录vmrun版本及快照前后状态；无用户指定VM，本轮未执行。
9. AI配置自有兼容API，先测试连接，再预览脱敏内容并确认发送；关闭AI后重复无AI主流程。没有凭据本轮BLOCKED。勿将Key写验收记录。
10. 浏览器检查六入口、失败提示、暂停任务、工作流停止/恢复、报告下载。退出服务确认本项目Web/Broker已释放。当前自动化浏览器仅页面和演示创建已确认，完整GUI待人工验收。

运行自动化：`python -m unittest discover -s tests -v`。日志与矩阵不可将Unit-tested、GUI-tested、Real-tool-tested互换。

