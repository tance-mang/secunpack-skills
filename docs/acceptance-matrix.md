# 验收矩阵

2026-12-09，Windows，Python 3.13.5。I=Implemented，U=Unit-tested，T=Integration-tested，G=GUI-tested，R=Real-tool-tested；“部分”只指本行描述。完整命令与证据见 acceptance-report.md。

| 模块 | I | U | T | G | R | Blocked / Unsupported |
| --- | --- | --- | --- | --- | --- | --- |
| 原12 Skills/教学与离线核心 | 是 | 是 | 是 | 部分 | 本机处理器 | 未改安全范围 |
| 六入口/首启向导/任务/报告 | 是 | 部分 | HTTP主流程 | 页面、演示创建 | 本机服务 | 新向导完整点击待验收；CDP超时 |
| Burp XML | 是 | 是 | 是 | 未执行完整上传 | 虚构XML | 不支持Burp项目文件 |
| Burp Bridge/Montoya | 是 | 是 | 协议 | 未执行 | javac/JAR | BurpGUI、Gradle/JUnit受阻；无具体版本兼容结论 |
| TShark/Wireshark | 是 | 是 | 是 | 未执行 | TShark4.6.10 pcap/pcapng/过滤 | GUI待验收；实时抓包未实现 |
| Nuclei | 导入/检测 | 是 | JSONL | 部分 | CLI未执行 | CLI缺失；主动扫描Unsupported |
| Yakit/Yak | 启动/JSON | 是 | 导入 | 未执行 | 发现Yakit | gRPC Unsupported；真实导出未执行 |
| IDA | 脚本/JSON | 路径/导入 | 部分 | 未执行 | 发现IDA Free9.5 | 许可/脚本实际执行Blocked |
| Ghidra | Headless/脚本/JSON | 输入防护 | Mock/导入 | 未执行 | 未执行 | 未安装，真实分析Blocked |
| MQTTX/Mosquitto | CLI/Broker | 防护/Mock | Mock | 未执行 | 仅发现GUI | CLI/Broker缺失，真实消息Blocked |
| phpStudy | 启动/HTTP/TCP | 是 | 本机健康检查 | 未执行 | 发现安装 | PHP/MySQL实际登录未执行，不修改配置 |
| VMware/Kali | vmrun/VMX/快照 | Mock | Mock确认流 | 未执行 | vmrun list成功0VM | 未提供专用VMX，启动/恢复Blocked |
| AI | 预览/取消/上限 | Mock | Mock HTTP | 未完整执行 | 未执行 | 无真实凭据Blocked |
| 工作流 | 固定Web步骤 | 是 | 是 | 未完整执行 | 内置处理器 | 任意DAG/即时取消Unsupported |
| 报告/政策 | MD/JSON/HTML | 是 | 是 | 部分 | 离线程序 | PDF降级浏览器打印，平台结果未知 |

没有Mock截图冒充真实工具结果。外部工具、许可证和用户实验资产无法通过单元测试替代。

