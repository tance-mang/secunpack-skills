# Windows 本地运行

安装 Python 3.10+，下载源码并解压，双击根目录 Start-SecUnpack.cmd。浏览器访问 http://127.0.0.1:8790/。首次运行依次检查环境、检测工具、跳过或配置 AI、创建演示项目、启动本机 Web 实验。没有外部工具也可运行。

手动启动：`python -m research.workbench`。关闭启动终端中的服务请按 Ctrl+C；程序回收自己创建的 Web 实验与 Broker。关闭浏览器标签不会停止服务。端口被占用时先关闭上一实例，不修改监听地址。Linux 可以使用同一 Python 命令，Windows 工具发现不适用。

工作台数据保存在当前目录 research-local.sqlite，包含原始敏感证据，只保存在本机，不加入 Git。备份前关闭服务并复制该数据库；删除数据库前自行备份。升级只新增表，不删除原表；回滚时使用升级前数据库副本。

Burp 扩展 JAR 位于 release/；安装流程见 integrations/burp-extension/README.md。其余工具均独立安装。工具中心可手动指定安装路径；不要求安装全部工具。

