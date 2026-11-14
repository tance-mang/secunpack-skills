# 实验 01｜观察本机程序的文件与网络行为

## 实验目标

在本机创建一个可控、无害的行为样本，并观察：

- 两个独立 Python 进程（服务端和客户端）；
- 客户端在实验目录创建一个固定文本文件；
- 客户端向本机 `127.0.0.1:8765` 发送一条固定测试消息；
- 服务端接收消息并在终端输出。

## 安全范围

- 只绑定和连接 `127.0.0.1`；
- 不连接公网或第三方设备；
- 不收集真实用户数据、密码或 Token；
- 不修改注册表、启动项、计划任务或系统配置；
- 不要求管理员权限；
- 不运行未知二进制文件；
- 只在本实验目录写入 `lab_data/demo_event.txt`。

## 环境

- Windows 10/11 或其他可运行 Python 的系统；
- Python 3.10 或更新版本；
- 可选：Process Explorer、Process Monitor、Wireshark + Npcap。

无需第三方 Python 包。

## 步骤

### 1. 启动服务端

在项目根目录打开终端：

```bash
python learning-paths/windows-behavior/labs/01-local-file-network/scripts/server.py
```

看到类似提示表示服务端已启动：

```text
[READY] Listening on http://127.0.0.1:8765
```

### 2. 观察服务端进程

打开任务管理器或 Process Explorer，找到对应的 Python 进程。记录进程名、PID（如果可见）和启动时间。不要仅凭 `python.exe` 名称推断其用途。

### 3. 运行客户端

打开第二个终端：

```bash
python learning-paths/windows-behavior/labs/01-local-file-network/scripts/client.py
```

预期输出：

```text
[FILE] Created: .../lab_data/demo_event.txt
[HTTP] Sending one fixed message to 127.0.0.1:8765
[HTTP] Response: 200
[DONE] Local-only lab completed.
```

路径分隔符和完整路径会因系统而异。

### 4. 观察文件行为

使用 Process Monitor：
1. 启动 Process Monitor；
2. 添加 Path contains `demo_event.txt` 的过滤条件；
3. 再运行一次客户端；
4. 观察创建和写入相关事件；
5. 记录进程名、操作、路径、结果和时间。

Process Monitor 过滤器会影响显示结果。请记录过滤器，不要把未显示的事件当作没有发生。

### 5. 观察网络行为（可选）

如果安装了 Wireshark 和 Npcap：
1. 选择 Npcap Loopback Adapter；
2. 开始捕获；
3. 再运行客户端；
4. 使用显示过滤器：

```text
tcp.port == 8765
```

观察本机回环 TCP 通信。若无法捕获，先确认接口、Npcap 安装和过滤器；客户端与服务端的成功输出仍可证明应用层请求得到响应，但不能替代数据包观察。

### 6. 停止服务端

在服务端终端按 `Ctrl+C`。

### 7. 清理

手动删除本实验目录下的：

```text
lab_data/demo_event.txt
```

本实验不提供自动递归清理功能，以避免误删用户数据。

## 复盘问题

1. 服务端与客户端分别是什么进程？
2. 哪个进程创建了 `demo_event.txt`？
3. 客户端连接的 IP 地址是什么？它意味着什么？
4. HTTP 200 响应说明了什么？
5. 哪些事实来自工具观察，哪些来自脚本设计说明？
6. 如果没有抓到 Wireshark 数据包，你能得出什么结论？不能得出什么结论？

## 故障排查

- **端口被占用：** 检查是否已有本实验服务端运行；不要结束不认识的系统进程。
- **客户端连接失败：** 确认服务端终端仍显示 READY，且客户端和服务端使用同一端口。
- **权限错误：** 不要直接以管理员身份运行；先确认项目目录是否可写。
- **Wireshark 无数据：** 检查 Npcap Loopback Adapter 和捕获过滤器/显示过滤器的区别。

## 预期结果

见 [`../../expected-results/01-local-file-network.md`](../../expected-results/01-local-file-network.md)。
