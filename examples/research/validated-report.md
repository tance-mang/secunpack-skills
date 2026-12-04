# 漏洞报告草稿（用户审核后自行提交）

## 漏洞摘要

    "sqli"

## 资产

    "http://127.0.0.1:8787/sqli"

## 授权范围

    {
      "title": "虚构 SQL 注入验收",
      "authorization": "自有内置教学处理器",
      "scope": [
        "http://127.0.0.1:8787/"
      ],
      "prohibited": [],
      "status": "active",
      "restrictions": "禁止破坏性测试",
      "created": "2026-12-04T05:59:06.677125+00:00"
    }

## 复现条件

    "未知，待人工填写；导入请求不等于已复现"

## 证据及来源时间

    {
      "type": "sqli",
      "target": "http://127.0.0.1:8787/sqli",
      "source": "nuclei",
      "source_time": "2026-11-30T00:00:00Z",
      "request": "GET /xss?q=hello HTTP/1.1\r\nHost: 127.0.0.1:8787\r\nCookie: [REDACTED]",
      "response": "HTTP/1.1 200 OK\r\n\r\nhello",
      "severity": "medium",
      "task": 1,
      "imported": "2026-12-04T05:59:06.698247+00:00",
      "verification": "validated",
      "confidence": "deterministic-bundled-lab",
      "cwe": "CWE-89",
      "cvss": null,
      "unknowns": [
        "扫描器命中不等于漏洞成立",
        "技术影响及复现条件尚待人工验证"
      ],
      "next_step": "在原授权范围内人工核对请求、响应与影响",
      "validations": [
        {
          "status": "validated",
          "case": "sqli",
          "fixed": false,
          "source": "learning-paths\\web-security\\labs\\01-local-web-security\\app\\server.py",
          "time": "2026-12-04T05:59:06.825045+00:00",
          "input": "x' OR '1'='1",
          "output": "<!doctype html>\n<html lang=\"zh-CN\"><head><meta charset=\"utf-8\">\n<meta name=[REDACTED] content=\"width=device-width, initial-scale=1\">\n<title>SQL 注入与参数化查询</title>\n<style>\nbody{font-family:system-ui,sans-serif;max-width:900px;margin:36px auto;padding:0 18px;line-height:1.65;background:#101018;color:#eee}\na{color:#b9a3ff} code,pre{background:#222230;padding:3px 6px;border-radius:5px;overflow-wrap:anywhere}\nsection{background:#1b1b28;border:1px solid #39394b;border-radius:12px;padding:16px;margin:16px 0}\ninput{padding:9px;width:min(440px,90%);border-radius:6px;border:1px solid #777}\nbutton{padding:9px 14px;border:0;border-radius:6px;cursor:pointer}\n.safe{border-left:4px solid #55c99a} .unsafe{border-left:4px solid #e58a8a}\n.small{color:#bbb;font-size:.92rem}\n</style></head><body>\n<header><p><a href=\"/\">SecUnpack V0.2 首页</a></p><h1>SQL 注入与参数化查询</h1></header>\n<section><h2>输入（最多 120 字符）</h2>\n<form method=\"GET\" action=\"/sqli\"><input name=[REDACTED] maxlength=\"120\" value=\"x&#x27; OR &#x27;1&#x27;=&#x27;1\" placeholder=\"例如 notebook\"><button>查询</button></form>\n<p class=\"small\">只对本地虚构产品表执行固定 SELECT，没有任意 SQL 执行接口。</p></section>\n<section class=\"unsafe\"><h2>脆弱查询（教学对照）</h2><p>用户输入被直接拼接进 SQL 命令结构。</p><pre>SELECT name, category FROM products WHERE name = &#x27;x&#x27; OR &#x27;1&#x27;=&#x27;1&#x27;</pre><p></p><ul><li>notebook — stationery</li><li>pencil — stationery</li><li>mouse — electronics</li><li>keyboard — electronics</li></ul></section>\n<section class=\"safe\"><h2>安全查询（参数化）</h2><p>SQL 结构与输入值分开传递。</p><pre>SELECT name, category FROM products WHERE name = [REDACTED] class=\"small\"><hr><p>仅限本机教学：127.0.0.1:8787。虚构数据，不要部署或对外暴露。</p></footer>\n</body></html>",
          "normal_output": "<!doctype html>\n<html lang=\"zh-CN\"><head><meta charset=\"utf-8\">\n<meta name=[REDACTED] content=\"width=device-width, initial-scale=1\">\n<title>SQL 注入与参数化查询</title>\n<style>\nbody{font-family:system-ui,sans-serif;max-width:900px;margin:36px auto;padding:0 18px;line-height:1.65;background:#101018;color:#eee}\na{color:#b9a3ff} code,pre{background:#222230;padding:3px 6px;border-radius:5px;overflow-wrap:anywhere}\nsection{background:#1b1b28;border:1px solid #39394b;border-radius:12px;padding:16px;margin:16px 0}\ninput{padding:9px;width:min(440px,90%);border-radius:6px;border:1px solid #777}\nbutton{padding:9px 14px;border:0;border-radius:6px;cursor:pointer}\n.safe{border-left:4px solid #55c99a} .unsafe{border-left:4px solid #e58a8a}\n.small{color:#bbb;font-size:.92rem}\n</style></head><body>\n<header><p><a href=\"/\">SecUnpack V0.2 首页</a></p><h1>SQL 注入与参数化查询</h1></header>\n<section><h2>输入（最多 120 字符）</h2>\n<form method=\"GET\" action=\"/sqli\"><input name=[REDACTED] maxlength=\"120\" value=\"notebook\" placeholder=\"例如 notebook\"><button>查询</button></form>\n<p class=\"small\">只对本地虚构产品表执行固定 SELECT，没有任意 SQL 执行接口。</p></section>\n<section class=\"unsafe\"><h2>脆弱查询（教学对照）</h2><p>用户输入被直接拼接进 SQL 命令结构。</p><pre>SELECT name, category FROM products WHERE name = &#x27;notebook&#x27;</pre><p></p><ul><li>notebook — stationery</li></ul></section>\n<section class=\"safe\"><h2>安全查询（参数化）</h2><p>SQL 结构与输入值分开传递。</p><pre>SELECT name, category FROM products WHERE name = [REDACTED] — stationery</li></ul></section><footer class=\"small\"><hr><p>仅限本机教学：127.0.0.1:8787。虚构数据，不要部署或对外暴露。</p></footer>\n</body></html>",
          "functional": true,
          "correction_observed": true,
          "limitation": "仅验证内置对照实现；XSS 案例验证 HTML 编码条件，未执行浏览器 JavaScript",
          "evidence_id": "V2-1",
          "source_sha256": "07795be12be9c2357d13acd061b31b1e368c4f7a5cc8a3fc6c27d642369a77d3"
        }
      ]
    }

## 技术影响

    "尚未独立验证"

## 修复建议

    "根据确认后的根因制定修复并在原授权范围复测"

## 验证状态

    "validated"

## 平台预检查

    {
      "status": "需要复核",
      "reason": "技术严重度 Unknown，不能用扫描器等级代替门槛判断",
      "severity": "unknown",
      "scanner_severity": "medium",
      "acceptance": "未由平台确认",
      "reward": "未知；限制：教学示例无奖金"
    }

## 未知信息

    [
      "扫描器命中不等于漏洞成立",
      "技术影响及复现条件尚待人工验证"
    ]

## 漏洞类型与 CWE

    {
      "type": "sqli",
      "cwe": "CWE-89"
    }

## 严重等级及依据

    "Unknown；扫描器等级不等于已评估的技术严重度"

## 复现步骤与验证记录

    [
      {
        "status": "validated",
        "case": "sqli",
        "fixed": false,
        "source": "learning-paths\\web-security\\labs\\01-local-web-security\\app\\server.py",
        "time": "2026-12-04T05:59:06.825045+00:00",
        "input": "x' OR '1'='1",
        "output": "<!doctype html>\n<html lang=\"zh-CN\"><head><meta charset=\"utf-8\">\n<meta name=[REDACTED] content=\"width=device-width, initial-scale=1\">\n<title>SQL 注入与参数化查询</title>\n<style>\nbody{font-family:system-ui,sans-serif;max-width:900px;margin:36px auto;padding:0 18px;line-height:1.65;background:#101018;color:#eee}\na{color:#b9a3ff} code,pre{background:#222230;padding:3px 6px;border-radius:5px;overflow-wrap:anywhere}\nsection{background:#1b1b28;border:1px solid #39394b;border-radius:12px;padding:16px;margin:16px 0}\ninput{padding:9px;width:min(440px,90%);border-radius:6px;border:1px solid #777}\nbutton{padding:9px 14px;border:0;border-radius:6px;cursor:pointer}\n.safe{border-left:4px solid #55c99a} .unsafe{border-left:4px solid #e58a8a}\n.small{color:#bbb;font-size:.92rem}\n</style></head><body>\n<header><p><a href=\"/\">SecUnpack V0.2 首页</a></p><h1>SQL 注入与参数化查询</h1></header>\n<section><h2>输入（最多 120 字符）</h2>\n<form method=\"GET\" action=\"/sqli\"><input name=[REDACTED] maxlength=\"120\" value=\"x&#x27; OR &#x27;1&#x27;=&#x27;1\" placeholder=\"例如 notebook\"><button>查询</button></form>\n<p class=\"small\">只对本地虚构产品表执行固定 SELECT，没有任意 SQL 执行接口。</p></section>\n<section class=\"unsafe\"><h2>脆弱查询（教学对照）</h2><p>用户输入被直接拼接进 SQL 命令结构。</p><pre>SELECT name, category FROM products WHERE name = &#x27;x&#x27; OR &#x27;1&#x27;=&#x27;1&#x27;</pre><p></p><ul><li>notebook — stationery</li><li>pencil — stationery</li><li>mouse — electronics</li><li>keyboard — electronics</li></ul></section>\n<section class=\"safe\"><h2>安全查询（参数化）</h2><p>SQL 结构与输入值分开传递。</p><pre>SELECT name, category FROM products WHERE name = [REDACTED] class=\"small\"><hr><p>仅限本机教学：127.0.0.1:8787。虚构数据，不要部署或对外暴露。</p></footer>\n</body></html>",
        "normal_output": "<!doctype html>\n<html lang=\"zh-CN\"><head><meta charset=\"utf-8\">\n<meta name=[REDACTED] content=\"width=device-width, initial-scale=1\">\n<title>SQL 注入与参数化查询</title>\n<style>\nbody{font-family:system-ui,sans-serif;max-width:900px;margin:36px auto;padding:0 18px;line-height:1.65;background:#101018;color:#eee}\na{color:#b9a3ff} code,pre{background:#222230;padding:3px 6px;border-radius:5px;overflow-wrap:anywhere}\nsection{background:#1b1b28;border:1px solid #39394b;border-radius:12px;padding:16px;margin:16px 0}\ninput{padding:9px;width:min(440px,90%);border-radius:6px;border:1px solid #777}\nbutton{padding:9px 14px;border:0;border-radius:6px;cursor:pointer}\n.safe{border-left:4px solid #55c99a} .unsafe{border-left:4px solid #e58a8a}\n.small{color:#bbb;font-size:.92rem}\n</style></head><body>\n<header><p><a href=\"/\">SecUnpack V0.2 首页</a></p><h1>SQL 注入与参数化查询</h1></header>\n<section><h2>输入（最多 120 字符）</h2>\n<form method=\"GET\" action=\"/sqli\"><input name=[REDACTED] maxlength=\"120\" value=\"notebook\" placeholder=\"例如 notebook\"><button>查询</button></form>\n<p class=\"small\">只对本地虚构产品表执行固定 SELECT，没有任意 SQL 执行接口。</p></section>\n<section class=\"unsafe\"><h2>脆弱查询（教学对照）</h2><p>用户输入被直接拼接进 SQL 命令结构。</p><pre>SELECT name, category FROM products WHERE name = &#x27;notebook&#x27;</pre><p></p><ul><li>notebook — stationery</li></ul></section>\n<section class=\"safe\"><h2>安全查询（参数化）</h2><p>SQL 结构与输入值分开传递。</p><pre>SELECT name, category FROM products WHERE name = [REDACTED] — stationery</li></ul></section><footer class=\"small\"><hr><p>仅限本机教学：127.0.0.1:8787。虚构数据，不要部署或对外暴露。</p></footer>\n</body></html>",
        "functional": true,
        "correction_observed": true,
        "limitation": "仅验证内置对照实现；XSS 案例验证 HTML 编码条件，未执行浏览器 JavaScript",
        "evidence_id": "V2-1",
        "source_sha256": "07795be12be9c2357d13acd061b31b1e368c4f7a5cc8a3fc6c27d642369a77d3"
      }
    ]

## 实际影响与限制

    "仅内置虚构靶场观察；不推断真实资产影响"

## 需要人工复核的问题

    [
      "扫描器命中不等于漏洞成立",
      "技术影响及复现条件尚待人工验证"
    ]