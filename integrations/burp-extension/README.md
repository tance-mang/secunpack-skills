# SecUnpack Bridge 0.4.0

独立 Montoya 扩展，仅用户右键选中的请求单向发送，不注册自动流量转发。

## 构建与安装

Windows 11 安装 JDK 21 与 Gradle，然后在此目录运行 `gradle clean test jar`。产物为 `build/libs/secunpack-bridge-0.4.0.jar`。依赖固定为 Montoya 2026.7（compileOnly，Burp 提供运行时）。本次已用 JDK 21 javac 编译并用 jar 打包；Gradle/JUnit 命令尚未实际执行。

Burp → Extensions → Installed → Add → Java → 选择 JAR。进入 SecUnpack Bridge 页，填写本地地址、任务 ID。在 SecUnpack 工作台点击“确认配对并生成令牌”，复制到扩展，点击 Test connection。然后在 Proxy/History 等位置选择记录，右键 Send to SecUnpack。批量默认关闭，需明确勾选，最多 100 条。

支持 Community/Professional 所共有的 Montoya 菜单 API，不依赖 Professional 扫描器。**真实 Burp GUI 加载未测试，不能声明已兼容任何具体 Burp 发行版。** API 编译通过只说明签名兼容 Montoya 2026.7。升级依赖需重新构建、测试和实际加载。

## 协议

POST /bridge/health 或 /bridge/records，Content-Type application/json，Authorization Bearer TOKEN。地址必须是 http://127.0.0.1:PORT；不跟随重定向。禁止 Origin/Sec-Fetch-Site 浏览器来源。令牌仅在工作台用户点击后生成，服务重启失效，可随时撤销。

records 请求：`{"task":1,"records":[{"url":"http://127.0.0.1:8787/xss","method":"GET","request":"BASE64","response":null,"time":"ISO-8601","source":"burp-selected-export"}]}`。

time 当前为导出时间，不声称为抓包时间。request/response 为原始字节 Base64；response null 表示缺失。单消息 512 KiB、请求 2 MiB。响应返回 imported、duplicates、failed 与每条 Finding ID/拒绝原因。原始 Base64 保存在本机 bridge_bytes 表，展示副本复用既有 Burp XML 解析器，规范化文本不代替原始二进制。连接状态依据最近 60 秒成功通信，不依据进程发现。

## 发布

GitHub Releases 可单独发布 tag `burp-bridge-v0.4.0`，附 JAR、SHA256、此文档和 CHANGELOG。发布前执行 Gradle 测试并在真实 Burp 加载；本次未创建 Release。不要打包令牌或研究数据库。

## 官方依据

- https://portswigger.net/burp/documentation/desktop/extend-burp/extensions/creating/set-up/manual-setup
- https://github.com/PortSwigger/burp-extensions-montoya-api
- https://github.com/PortSwigger/burp-extensions-montoya-api-examples/tree/main/contextmenu
