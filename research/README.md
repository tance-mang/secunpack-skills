# V0.3 使用与验收说明

本模块只使用 Python 标准库，无 API Key、账户或云服务。所有导入和原始证据在本机 SQLite；不要提交数据库。原始证据是规范化后的原始字段，保留 SHA256 索引；请另行保管原始导出文件。脱敏是启发式规则，分享报告前必须人工检查非标准凭据和个人信息。

## 演示

在仓库根目录依次运行（新数据库的 ID 为 1、2、3）：

```powershell
python -m research task examples/research/task.json
python -m research import 1 nuclei examples/research/nuclei.jsonl
python -m research policy 1 examples/research/policy.json
python -m research check 2 3
python -m research report 2 3
python -m research serve
```

访问 http://127.0.0.1:8790/ 查看任务、线索和政策；访问 http://127.0.0.1:8790/report/2/3 查看报告。页面为只读，管理通过 CLI 完成；不加载外部资源。禁止反向代理或隧道对外暴露。

支持 nuclei JSON 数组、单对象和 JSONL；Burp 支持 HTTP history 的 items XML（明文或 base64）。裸 HTTP、Burp 项目文件等格式明确拒绝。无 HTTP 证据的 Nuclei 命中仍可作为疑似记录，不能人工确认。所有导入批次先检查目标范围，任一越界则整批拒绝。范围采用协议、主机、端口及路径边界精确匹配，不支持通配域名。禁止事项的 URL 排除范围由代码强制实施，其他文字约束仅记录；本版本不执行任何测试请求。

政策 JSON 字段见演示文件：scope、excluded、minimum、source、source_date、reward_limits。自由文本保留为未解析文本，返回规则不足；请由用户提取成结构化规则后导入，复杂条款仍需人工审阅。日期是用户提供的来源日期，不代表联网核验或政策仍有效。

人工验证记录：`python -m research review 2 confirmed 审核人 "具体证据依据"`。这表示人的判断，不表示软件复现成功。所有历史审核保留。CWE/CVSS 暂不推导。无 AI 提供商集成，模板流程完全离线。

## 审计与界限

基线提交 df0e5b6046eea752b9e93dc125e29d25916a002c。原有 8 个 Skills、Windows 8 课、Web 5 课、两套 loopback 实验、7 项自动化测试和历史运行记录保留。未改动教学服务。

本次新增 research 包、3 份虚构输入、研究测试、版本说明及实际运行记录；扩展 sec-report、README、CHANGELOG、.gitignore。

实际测试见 tests/v0.3-test-run.txt。自动化覆盖本地端到端及 HTTP 页面、越界原子拒绝、路径歧义、格式拒绝、Burp base64、未知政策和脱敏；原有 7 项也全部通过。未进行跨模型教学测试、真实项目政策验收和浏览器人工视觉验收。

仍有限制：UI 为只读记录查看；任务状态在创建时指定，尚无编辑流程；自由文本政策语义提取、自动证据可信度分析、CWE/CVSS 依据审查和可选 AI 接口未实现。不得将这些描述为已完成。

长期未实现：自动发现、主动漏洞复现、失败诊断、证据去重、CTF/Flag 自动验证、修复复测和平台提交。

V0.4 优先：1. 带审计记录的任务/证据编辑 UI；2. 保留条款引用的政策提取与人工确认；3. 授权隔离环境中的复现及修复复测。

## 后续增量（2026-12-03）

以上为首轮 V0.3 历史边界。现在增加内置处理器验证、复测及完全相同记录去重；见 ../workflows/research.md。未实现通用主动复现或语义去重。
