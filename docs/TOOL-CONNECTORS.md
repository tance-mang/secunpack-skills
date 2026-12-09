# 工具能力与连接

检测、启动、导入、执行、真实连接是不同能力。工具注册表提供 detected / launchable / import_ready / connected / automatable / verified、时间与 capabilities；版本调用成功不等于建立连接。工具中心先选择卡片，再检查版本、配置路径或打开软件。版本检查结果显示在操作区，不冒充持续连接。

| 工具 | 可用入口 | 限制 |
| --- | --- | --- |
| Burp | XML 文件、配对 Bridge、GUI 启动 | 不调用扫描器，不自动转发历史；实际 GUI 未验收 |
| Wireshark / TShark | GUI 启动、离线 pcap/pcapng、固定协议过滤 | ≤1 MiB、前1000包、15秒；无持续抓包 |
| Nuclei | JSON/JSONL 导入、版本 | 不主动扫描 |
| Yakit / Yak | GUI启动、版本/安装信息、分析JSON | 不使用未确认的 gRPC |
| IDA | GUI启动、IDAPython 手动导出JSON | 许可和IDAPython版本需用户确认 |
| Ghidra | GUI、analyzeHeadless固定脚本、分析JSON | PE/ELF ≤1 MiB，120秒，不执行样本 |
| MQTTX | GUI、独立CLI conn/pub/sub | 仅127.0.0.1；需确认、无命令行密码 |
| phpStudy | GUI、本机HTTP检查、数据库TCP检查 | TCP可达不代表登录，不修改配置 |
| VMware / Kali | GUI、vmrun、用户登记VMX | 只管理登记配置；Host-only/LAN Segment |
| Mosquitto | 独立实验Broker | 仅本项目创建的进程可停止 |

IDA 导出脚本：integrations/ida/export_analysis.py；Ghidra：integrations/ghidra/SecUnpackExport.java。通用分析 JSON 必须含 summary、source_time，可包含 functions、strings、xrefs。数据导入不代表分析器执行成功。

连接器结构化参数调用工具，禁止任意 Shell 接口；未实现能力明确报错。已发现路径不代表工具许可证、插件与运行环境可用。实际测试状态见 acceptance-matrix.md。


抓包导入在没有TShark时仍保存原始证据并显示unavailable；解析失败显示failed。输入导入结果中的证据编号可重新解析或经确认下载原始文件。文件头校验不等于完整格式验证，只有解析成功才标记parsed。原始内容不会自动进入报告或AI。
