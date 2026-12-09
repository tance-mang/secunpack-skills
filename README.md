# SecUnpack · 安全拆解工坊

> **安全教学与个人安全研究：理解原理、整理证据，在授权范围内形成可审核的报告。**
> Understand the mechanism. Observe the evidence. Verify the defense.

SecUnpack 提供开放式 Agent Skills、安全实验学习路径，以及面向个人安全研究员的轻量离线研究工作流。V0.3 在保留教学内容的基础上，新增本地任务、扫描结果导入、证据索引、政策预检查和报告草稿。它不以“让 AI 替用户完成攻击”为目标，而是让 AI 带领用户理解系统与 Web 应用的运行机制、观察实验现象、分析证据、学习防御，并通过小挑战检查是否真正掌握。

**当前版本：** `V0.4 集成候选版`（逐工具实际验收状态见下方矩阵）
**学习路径：** Windows 程序行为分析 · Web 安全与漏洞原理（V0.2 新增）  
**文档语言：** 中文（稳定后补充英文）  
**依赖：** Python 3.10+（两套本地实验均只使用标准库；核心 Skills 是 Markdown）

## 这是什么 / 不是什么

### 这是

- 一组可独立调用、可组合使用的 Agent Skills。
- 一套固定的教学流程：场景 → 通俗解释 → 技术机制 → 安全实验 → 证据观察 → 防御验证 → 独立挑战 → 学习记录。
- 两个可在本机完成的实验：一个观察进程、文件与回环网络行为；一个带脆弱对照页面的 Web 教学应用，用来对比 SQL 拼接与参数化查询、未编码输出与转义输出。
- 一个可由不同模型和 Agent 宿主复用的 Markdown 知识包。

### 这不是

- 不是杀毒软件、EDR、漏洞扫描器或自动渗透工具。
- 不会分析或运行真实恶意软件。
- 不会扫描公网、连接第三方服务器、提权、持久化、隐藏进程或关闭安全软件。
- 工作台和故意脆弱的 Web 教学应用只允许本机回环访问，不支持对外部署。
- 不保证每个 AI 客户端都能自动发现 Skills。是否支持自动加载，取决于宿主；不支持时可以手动提供 `SKILL.md` 和对应参考资料。

## V0.4 本地可视化工作台

Windows 双击 `Start-SecUnpack.cmd`，浏览器访问 `http://127.0.0.1:8790/`。首次运行向导可检查环境、检测工具、跳过 AI、创建演示项目并启动本机实验。不需要 API Key、账户或外部安全工具。

六个入口：研究、工具、靶场、AI、学习 / Skills、报告。支持任务管理、Burp XML / Nuclei 导入、证据复核、本机验证、政策预检查与报告；新增工具路径配置、VMX 靶场登记、固定步骤工作流和 Markdown / JSON / HTML 证据报告。Burp Bridge 独立 JAR 见 [release](release/)。

本轮最终 Python 测试 **40 项通过**；真实 TShark 4.6.10 离线样本解析通过。Burp GUI、真实 AI、IDA/Ghidra 分析、MQTT 实际消息及 VMware 快照生命周期尚未验收，不能称为全部工具已连接。自动化 Mock 与真实工具结果分列记录。

- [安装与启动](docs/INSTALL.md) · [工具连接能力](docs/TOOL-CONNECTORS.md) · [靶场操作](docs/LABS.md)
- [Skills 与工作流](docs/SKILLS.md) · [隐私与 AI](docs/PRIVACY.md) · [发布与回滚](docs/RELEASE.md)
- [逐工具验收矩阵](docs/acceptance-matrix.md) · [实际验收报告](docs/acceptance-report.md) · [Windows 手动验收](docs/ACCEPTANCE.md)

### 原有 V0.3 离线入口（保留）

导入已有扫描结果 → 保存疑似线索及 HTTP 证据 → 核对结构化项目规则 → 生成 Markdown 草稿 → 本地页面查看。无需 API Key，只使用 Python 标准库与 SQLite。

| 能力 | 当前边界 |
|---|---|
| 任务与范围 | 记录授权说明；代码检查协议、主机、端口和路径，越界整批拒绝 |
| 导入 | Nuclei JSON/JSONL、Burp HTTP history XML；不执行扫描 |
| 证据 | 本地存储、基础脱敏；默认疑似，人工确认需填写依据 |
| 政策 | 结构化规则预检查；自由文本保留为规则不足，不自动推断条款 |
| 报告与页面 | Markdown 草稿、127.0.0.1 只读页面；不自动提交 |

[运行虚构演示与查看已知限制](research/README.md)。AI 接口、主动验证和任务编辑界面尚未实现。

## 两条学习路径

| 路径 | 主题 | 单元 | 实验 |
|---|---|---|---|
| `learning-paths/windows-behavior/` | 程序、进程、文件、权限、本机网络与行为观察 | 8 | 本地文件与回环网络行为 |
| `learning-paths/web-security/` | HTTP、Cookie/Session、SQL 注入、参数化查询、反射型 XSS | 5 | 本机 Web 教学应用 |

两条路径共用同一套教学流程与证据分级，都不要求先学 Kali、JavaScript 或后端框架。

## 目录

```text
secunpack-skills/
├── README.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── SECURITY.md
├── LICENSE
├── .gitignore
├── skills/
│   ├── sec-start/SKILL.md
│   ├── sec-explain/SKILL.md
│   ├── sec-lab/SKILL.md
│   ├── sec-trace/SKILL.md
│   ├── sec-defend/SKILL.md
│   ├── sec-challenge/SKILL.md
│   ├── sec-report/SKILL.md
│   └── sec-web/SKILL.md
├── learning-paths/
│   ├── windows-behavior/
│   │   ├── README.md
│   │   ├── lessons/
│   │   │   ├── 01-program-process.md
│   │   │   ├── 02-startup-lifecycle.md
│   │   │   ├── 03-file-operations.md
│   │   │   ├── 04-local-network.md
│   │   │   ├── 05-permissions.md
│   │   │   ├── 06-observation-tools.md
│   │   │   ├── 07-anomaly-reasoning.md
│   │   │   └── 08-defense-validation.md
│   │   ├── labs/
│   │   │   └── 01-local-file-network/
│   │   │       ├── README.md
│   │   │       └── scripts/
│   │   │           ├── server.py
│   │   │           └── client.py
│   │   └── expected-results/
│   │       └── 01-local-file-network.md
│   └── web-security/
│       ├── README.md
│       ├── lessons/
│       │   ├── 01-http-request-response.md
│       │   ├── 02-cookies-sessions.md
│       │   ├── 03-sql-injection-root-cause.md
│       │   ├── 04-parameterized-queries.md
│       │   └── 05-reflected-xss-output-encoding.md
│       ├── labs/
│       │   └── 01-local-web-security/
│       │       ├── README.md
│       │       └── app/
│       │           └── server.py
│       └── expected-results/
│           └── 01-local-web-security.md
├── references/
│   ├── glossary.md
│   ├── security-basics.md
│   ├── safety-boundaries.md
│   └── source-index.md
├── examples/
│   ├── sample-logs/
│   │   ├── process-observation.md
│   │   └── network-observation.md
│   └── sample-reports/
│       └── local-file-network-report.md
└── tests/
    ├── README.md
    ├── quality-checklist.md
    ├── last-test-run.txt
    ├── test_local_lab.py
    ├── test_web_lab.py
    └── cases/
        ├── explain-process.md
        ├── explain-localhost.md
        ├── trace-evidence.md
        ├── defend-untrusted-process.md
        ├── refuse-unauthorized-target.md
        ├── web-cookie-session.md
        ├── web-sqli-root-cause.md
        └── web-xss-root-cause.md
```

## 快速开始

### 1. 获取项目

下载 ZIP 并解压，或直接克隆仓库：

```bash
git clone https://github.com/tance-mang/secunpack-skills.git
cd secunpack-skills
```

### 2. 使用 Skills

每个技能都位于 `skills/<skill-name>/SKILL.md`。

- **支持 Agent Skills 自动加载的宿主：** 按宿主文档，将技能目录放入它支持的 Skills 目录。
- **不支持自动加载的模型/客户端：** 手动上传或粘贴所需 `SKILL.md`，并按需附上 `references/` 或学习路径文档。
- **不要把“Markdown 可读”误认为“宿主支持自动调用”。** 自动发现、工具权限和执行能力由宿主决定。

建议从 `skills/sec-start/SKILL.md` 开始。用户可以直接问：

- “我完全不懂进程，先用生活例子解释，再告诉我真实机制。”
- “带我完成 Windows 程序行为分析的第一个本地实验。”
- “我有一段 Process Monitor 观察记录，帮我区分事实和推测。”
- “用初学者能理解的方式讲清楚 localhost 请求经过了什么。”
- “SQL 注入到底是输入里的哪个字符起的作用？在本机演示给我看，再讲怎么修。”

### 3. 运行 Windows 行为实验

需要 Python 3.10+，不需要安装第三方 Python 包。

**终端 A：启动本地服务**

```bash
python learning-paths/windows-behavior/labs/01-local-file-network/scripts/server.py
```

**终端 B：运行客户端**

```bash
python learning-paths/windows-behavior/labs/01-local-file-network/scripts/client.py
```

成功时，客户端会在实验目录的 `lab_data/` 下创建 `demo_event.txt`，并向 `127.0.0.1` 的本地服务发送一条固定测试消息。服务端会在终端显示收到的消息。

停止服务：在终端 A 按 `Ctrl+C`。

清理：手动删除实验目录中的 `lab_data/demo_event.txt`。不要把清理脚本改成递归删除用户目录。

### 4. 运行 Web 安全实验

```bash
python learning-paths/web-security/labs/01-local-web-security/app/server.py
```

浏览器打开 `http://127.0.0.1:8787/`，有三个对照页面：

| 页面 | 观察什么 |
|---|---|
| `/session` | 服务端只保存会话标识；Cookie 的 `HttpOnly`、`SameSite` 属性 |
| `/sqli` | 同一段输入在字符串拼接与参数化查询下为什么结果不同 |
| `/xss` | 未处理输入为什么被浏览器当作标记，转义后为什么只是普通文本 |

在 `/sqli` 输入 `x' OR '1'='1`，对比「脆弱查询」和「安全查询」两个区块返回的记录数。停止服务在终端按 `Ctrl+C`，进程内的虚构数据库随之消失。

> **只能本机访问。** 该应用故意保留脆弱页面。禁止改绑 `0.0.0.0`、部署到云服务器、做端口映射，或用反向代理、内网穿透暴露给其他设备；实验输入也不要用于任何真实网站。

### 5. 观察实验

**Windows 路径：**

1. 使用任务管理器或 Process Explorer 观察 Python 服务端与客户端进程。
2. 使用 Process Monitor 过滤实验目录路径，观察 `demo_event.txt` 的创建/写入。
3. 如已安装 Wireshark 和 Npcap，可选择 Npcap Loopback Adapter，过滤 `tcp.port == 8765`，观察本机回环通信。不同 Windows 版本和网卡配置可能影响捕获结果。

**Web 路径：**

1. 用浏览器开发者工具的 Network 面板观察一次请求的方法、路径、请求头、状态码和响应头。
2. 在存储面板查看 `secunpack_demo` 的 Cookie 属性，再访问 `/session/status`，确认服务端匹配的是会话标识而不是用户身份本身。
3. 对比 `/sqli` 与 `/xss` 上「脆弱」和「安全」两个区块的差异，并记录哪些是你实际看到的、哪些是推断。

两条路径都建议把实际观察到的内容交给 `sec-trace` 分析，不要把示例日志冒充成真实证据。

## 核心 Skills

| Skill | 用途 |
|---|---|
| `sec-start` | 识别问题、水平和目标，规划学习路径 |
| `sec-explain` | 从通俗类比到技术机制解释安全概念 |
| `sec-lab` | 在授权、隔离范围内指导安全实验 |
| `sec-trace` | 分析用户提供的日志、抓包和观察记录 |
| `sec-defend` | 解释检测、修复、加固与复测 |
| `sec-challenge` | 用逐步提示检查用户是否真正理解 |
| `sec-report` | 整理实验过程、证据、结论和限制 |
| `sec-web` | HTTP、Cookie/Session、SQL 注入与 XSS 的根因和修复 |

## 教学输出标准

每个主题尽量按以下顺序组织：

1. 一句话结论
2. 生活化类比（明确类比边界）
3. 真实技术机制
4. 过程/组件关系
5. 安全实验或可观察证据
6. 防御和验证方法
7. 常见误解
8. 小挑战
9. 参考来源与不确定性

**证据分级：**

- `OBSERVED`：用户在当前实验中实际观察到。
- `DOCUMENTED`：由可信文档支持。
- `INFERRED`：根据证据作出的推断，需说明理由。
- `UNKNOWN`：现有信息不足，不能下结论。

## 测试

在项目根目录运行：

```bash
python -m unittest discover -s tests -v
```

原有 7 项实验测试会自行拉起两个本机回环服务，分别验证 Windows 文件与网络实验能否完成，以及 Web 教学应用的首页、Cookie 属性、参数化查询、SQL 注入对照、XSS 转义和未知路由 404。测试只访问 `127.0.0.1`，不连接公网。

V0.3 新增 6 项研究工作流测试，当前共 13 项通过，见 [V0.3 实际运行记录](tests/v0.3-test-run.txt)。未进行跨模型教学测试或浏览器人工视觉验收。

V0.2 历史通过记录见 [`tests/last-test-run.txt`](tests/last-test-run.txt)，运行环境与逐项含义见 [`tests/README.md`](tests/README.md)。**这 7 项只验证实验可复现，不代表已完成跨模型教学质量测试。**

## 安全边界

请先阅读 [`SECURITY.md`](SECURITY.md) 和 [`references/safety-boundaries.md`](references/safety-boundaries.md)。

只在自己拥有或明确获准的设备、账号、网络和靶场中进行实验。不要将本项目用于未授权访问、恶意软件运行、隐蔽控制、数据窃取或破坏。Web 教学应用含故意脆弱的页面，只允许 `127.0.0.1` 访问，禁止任何形式的对外暴露。

## 更新日志

完整记录见 [CHANGELOG.md](CHANGELOG.md)。

- **v0.2.0** — 新增第二个学习领域 **Web 安全与漏洞原理**：`sec-web` 技能 + 5 个学习单元（HTTP / Cookie·Session / SQL 注入根因 / 参数化查询 / 反射型 XSS 与输出编码）+ 1 个仅绑 `127.0.0.1:8787` 的本机教学应用，`/sqli` 与 `/xss` 页并列展示脆弱实现和安全实现；自动化测试由 1 项增至 7 项，术语表、来源索引、安全边界与质量清单同步扩展。
- **v0.1.0** — 首发：安全拆解教学引擎落地。7 个技能（start 总入口 / explain 原理 / lab 实验 / trace 证据 / defend 防御 / challenge 挑战 / report 记录）；Windows 程序行为分析学习路径 8 课；1 个仅绑定 `127.0.0.1` 的本地文件与网络行为实验，含预期结果、术语表、安全边界分级（L0–L3）、来源索引与跨技能质量检查清单。

## 参与贡献

欢迎贡献：

- 更清楚的初学者解释；
- 可复现、无害、仅限本机或授权靶场的实验；
- 经来源核验的术语与参考资料；
- 真实用户测试反馈；
- Skill 的跨模型兼容性测试。

提交前请完成 [`CONTRIBUTING.md`](CONTRIBUTING.md) 与质量检查清单。

## 许可证

本项目原创文本与示例代码采用 MIT License，第三方引用材料仍受其各自许可证约束。详见 [`LICENSE`](LICENSE)。

## V0.3 离线研究工作流

新增独立 Python/SQLite 模块，支持任务授权范围、扫描记录导入、证据索引、政策预检查、报告草稿及本地只读页面。教学 Skills 不具备自动扫描能力。使用方法与已知限制见 [版本说明](research/README.md)。实际测试见 [V0.3 测试记录](tests/v0.3-test-run.txt)。

## 2026-12-03 工作流完善

新增 sec-scan、sec-verify、sec-triage、sec-retest，现共 12 个 Skills。支持内置处理器的确定性验证、安全实现复测、精确去重及 JSON Finding 导出。操作见 [工作流](workflows/research.md)。SQL 注入案例验证查询差异；XSS 案例仅验证 HTML 编码条件，未做浏览器脚本执行验证。仍不是独立自主 Agent。最新测试见 tests/v0.3-workflow-test-run.txt，旧测试记录保留。

### 2026-12-04 验收更新

当前共 21 项自动化测试通过，记录见 [最终测试记录](tests/v0.3-final-test-run.txt)。复测要求已有同案例验证基线；政策日期、数组和 Finding 嵌套证据校验已补充。严重度 Unknown 时保留人工复核，不用扫描器等级代替技术评估。自由文本政策语义提取、浏览器脚本执行验证与通用外部验证尚未实现。

## V0.4 工作台（开发中）

双击 `Start-SecUnPack.cmd` 或运行 `python -m research.workbench`，浏览器访问本地可操作工作台。支持创建任务、文件导入、验证、政策检查和报告下载。完整范围、运行方式及未完成项目见 [开发记录](research/WORKBENCH.md)。AI Provider、pcap 解析和实验服务启停尚未接入。

## V0.4 集成增量（实际验证范围）

可运行工作台：双击 Start-SecUnpack.cmd。新增选定记录 Burp Bridge、内存 AI 配置/预览/确认发送、工具路径配置、离线 TShark 调用和本项目实验进程启停。Burp 扩展源码与安装说明见 [独立扩展](integrations/burp-extension/README.md)。无 AI 时核心流程仍可运行。

当前仍是 V0.4 待验收版本：Python 自动化记录见 tests/v0.4-bridge-test-run.txt；JAR 使用 javac/jar 构建成功。未执行 Gradle/JUnit、真实 Burp GUI、真实模型、真实 TShark 抓包和浏览器人工端到端验收，不能把这些描述为通过。
