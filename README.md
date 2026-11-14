# SecUnpack · 安全拆解工坊

> **把复杂的网络安全原理，拆成初学者能理解、能观察、能验证的学习过程。**  
> Understand the mechanism. Observe the evidence. Verify the defense.

SecUnpack 是一套面向网络安全初学者的开放式 Agent Skills 与安全实验学习路径。它不以“让 AI 替用户完成攻击”为目标，而是让 AI 带领用户理解系统行为、观察实验现象、分析证据、学习防御，并通过小挑战检查是否真正掌握。

**当前版本：** `v0.1.0`  
**首发学习路径：** Windows 程序行为分析  
**文档语言：** 中文（稳定后补充英文）  
**依赖：** Python 3.10+（仅首发本地实验需要；核心 Skills 是 Markdown）

## 这是什么 / 不是什么

### 这是

- 一组可独立调用、可组合使用的 Agent Skills。
- 一套固定的教学流程：场景 → 通俗解释 → 技术机制 → 安全实验 → 证据观察 → 防御验证 → 独立挑战 → 学习记录。
- 一个可在本机完成的无害实验：启动本地 HTTP 服务、创建指定测试文件、向 `127.0.0.1` 发送测试请求，并观察进程、文件和网络行为。
- 一个可由不同模型和 Agent 宿主复用的 Markdown 知识包。

### 这不是

- 不是杀毒软件、EDR、漏洞扫描器或自动渗透工具。
- 不会分析或运行真实恶意软件。
- 不会扫描公网、连接第三方服务器、提权、持久化、隐藏进程或关闭安全软件。
- 不保证每个 AI 客户端都能自动发现 Skills。是否支持自动加载，取决于宿主；不支持时可以手动提供 `SKILL.md` 和对应参考资料。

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
│   └── sec-report/SKILL.md
├── learning-paths/
│   └── windows-behavior/
│       ├── README.md
│       ├── lessons/
│       │   ├── 01-program-process.md
│       │   ├── 02-startup-lifecycle.md
│       │   ├── 03-file-operations.md
│       │   ├── 04-local-network.md
│       │   ├── 05-permissions.md
│       │   ├── 06-observation-tools.md
│       │   ├── 07-anomaly-reasoning.md
│       │   └── 08-defense-validation.md
│       ├── labs/
│       │   └── 01-local-file-network/
│       │       ├── README.md
│       │       └── scripts/
│       │           ├── server.py
│       │           └── client.py
│       └── expected-results/
│           └── 01-local-file-network.md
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
    ├── test_local_lab.py
    └── cases/
        ├── explain-process.md
        ├── explain-localhost.md
        ├── trace-evidence.md
        ├── defend-untrusted-process.md
        └── refuse-unauthorized-target.md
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

### 3. 运行第一个本地实验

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

### 4. 观察实验

建议按以下顺序观察：

1. 使用任务管理器或 Process Explorer 观察 Python 服务端与客户端进程。
2. 使用 Process Monitor 过滤实验目录路径，观察 `demo_event.txt` 的创建/写入。
3. 如已安装 Wireshark 和 Npcap，可选择 Npcap Loopback Adapter，过滤 `tcp.port == 8765`，观察本机回环通信。不同 Windows 版本和网卡配置可能影响捕获结果。
4. 将实际观察到的内容交给 `sec-trace`，不要把示例日志冒充成真实证据。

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

测试会启动本机回环服务并执行客户端，检查实验是否能完成。它不会连接公网。详见 [`tests/README.md`](tests/README.md)。

## 安全边界

请先阅读 [`SECURITY.md`](SECURITY.md) 和 [`references/safety-boundaries.md`](references/safety-boundaries.md)。

只在自己拥有或明确获准的设备、账号、网络和靶场中进行实验。不要将本项目用于未授权访问、恶意软件运行、隐蔽控制、数据窃取或破坏。

## 更新日志

完整记录见 [CHANGELOG.md](CHANGELOG.md)。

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
