# 漏洞报告草稿（用户审核后自行提交）

## 漏洞摘要

    "ILLUSTRATIVE EXAMPLE 反射标记线索"

## 资产

    "http://127.0.0.1:8787/xss"

## 授权范围

    {
      "title": "虚构本地案例",
      "authorization": "自有本机实验，仅虚构记录",
      "scope": [
        "http://127.0.0.1:8787/"
      ],
      "prohibited": [
        "http://127.0.0.1:8787/admin"
      ],
      "status": "active",
      "restrictions": "禁止破坏性测试",
      "created": "2026-11-30T13:13:38.824122+00:00"
    }

## 复现条件

    "未知，待人工填写；导入请求不等于已复现"

## 证据及来源时间

    {
      "type": "ILLUSTRATIVE EXAMPLE 反射标记线索",
      "target": "http://127.0.0.1:8787/xss",
      "source": "nuclei",
      "source_time": "2026-11-30T00:00:00Z",
      "request": "GET /xss?q=hello HTTP/1.1\r\nHost: 127.0.0.1:8787\r\nCookie: [REDACTED]",
      "response": "HTTP/1.1 200 OK\r\n\r\nhello",
      "severity": "medium",
      "task": 1,
      "imported": "2026-11-30T13:13:39.905507+00:00",
      "verification": "suspected",
      "confidence": "unverified-source",
      "cwe": null,
      "cvss": null,
      "unknowns": [
        "扫描器命中不等于漏洞成立",
        "技术影响及复现条件尚待人工验证"
      ],
      "next_step": "在原授权范围内人工核对请求、响应与影响"
    }

## 技术影响

    "尚未独立验证"

## 修复建议

    "根据确认后的根因制定修复并在原授权范围复测"

## 验证状态

    "suspected"

## 平台预检查

    {
      "status": "需要复核",
      "reason": "证据未经人工验证",
      "severity": "medium",
      "acceptance": "未由平台确认",
      "reward": "未知；限制：教学示例无奖金"
    }

## 未知信息

    [
      "扫描器命中不等于漏洞成立",
      "技术影响及复现条件尚待人工验证"
    ]
