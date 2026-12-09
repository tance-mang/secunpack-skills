# 靶场中心

保留原 Web/Windows 学习路径。新增模板位于 lab_manager/templates/catalog.json。点击“查看实验模板与步骤”，可登记配置；配置登记成功不代表实验已启动。

- Web：启动本机实验，打开127.0.0.1:8787，创建演示任务，验证XSS/SQLi，规则预检查、报告、复测。验证执行内置处理器；XSS不执行浏览器脚本。
- 网络：手动登记专用Kali与靶机VMX，确认Host-only或LAN Segment。查询状态；启动/快照/恢复使用固定vmrun命令。恢复和停止需一次性二次确认。没有测试VM时用 examples/research/fictional-dns.pcap 离线演示。
- 逆向：审查 examples/reverse/sample.c，可直接选择同目录已由GCC编译的无害sample.exe（未执行），或自行编译无害PE/ELF，使用IDA导出脚本或Ghidra离线分析。当前未完成真实逆向工具验收，可导入已导出的分析JSON；不得将此降级称作工具分析成功。
- MQTT：配置独立MQTTX CLI与Mosquitto路径，启动本项目Broker（默认18883），确认本机发布/订阅参数。连接命令8秒超时会显示失败，不假装连接。当前缺少CLI/Broker，真实消息验收受阻。

服务健康检查只访问127.0.0.1，不跟随跳转到外网。phpStudy站点可通过靶场名称与本机地址描述登记；不修改已有站点配置。移除配置不删除虚拟机或用户文件。当前流程串行，不自动同时启动大型VM。

