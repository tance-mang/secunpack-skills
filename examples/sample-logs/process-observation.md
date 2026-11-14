# 示例：Process Monitor 观察记录

> **ILLUSTRATIVE EXAMPLE｜虚构示例，不是实际用户设备的取证记录。**

| 时间 | 进程 | 操作 | 路径 | 结果 |
|---|---|---|---|---|
| 10:00:01 | python.exe | CreateFile | `...\lab_data\demo_event.txt` | SUCCESS |
| 10:00:01 | python.exe | WriteFile | `...\lab_data\demo_event.txt` | SUCCESS |

## 如何解读

- `OBSERVED（示例数据）`：表格展示了两条示例事件。
- `DOCUMENTED`：实验客户端会在指定目录创建并写入测试文件。
- `INFERRED`：如果真实观察中的进程路径、时间和操作与运行客户端相符，可以认为这些事件与实验相符。
- `UNKNOWN`：仅凭该表无法判断进程是否还执行了其他操作。

真实报告必须替换为用户实际捕获的数据，并注明过滤器、时间范围和工具版本。
